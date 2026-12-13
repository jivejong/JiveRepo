// Bounded pull of the trailing 90 days of Chicago crime data (Socrata dataset
// ijzp-q8t2, "Crimes - 2001 to Present") straight into Postgres via EF Core.
//
// Never widen the $where filter below into a full-table pull - that dataset has
// several million rows going back to 2001.
//
// Optional SOCRATA_APP_TOKEN in the environment avoids throttling at higher volumes;
// not required at this (90-day) volume.

using System.Globalization;
using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Data;
using SuperHeroOps.Data.Configuration;
using SuperHeroOps.Ingestion.Crime;

EnvFileLoader.LoadFromRepoRootIfPresent();

const int TrailingWindowDays = 90;
const int PageSize = 5000;
const int InsertBatchSize = 2000;

using var http = CreateSocrataClient();
var jsonOptions = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };

var cutoff = DateTime.UtcNow.Date.AddDays(-TrailingWindowDays);
var cutoffText = cutoff.ToString("yyyy-MM-ddTHH:mm:ss.fff", CultureInfo.InvariantCulture);

Console.WriteLine($"Pulling Chicago crime data (dataset ijzp-q8t2) for the trailing {TrailingWindowDays} days (>= {cutoffText})...");

var rawRecords = await FetchAllPagesAsync(http, cutoffText, jsonOptions, PageSize);
if (rawRecords is null)
{
    return 1;
}

var incidents = CrimeIngestion.ParseIncidents(rawRecords);

var dbOptions = SuperHeroOpsDbContextOptionsFactory.Build();
await using var db = new SuperHeroOpsDbContext(dbOptions);

Console.WriteLine();
Console.WriteLine("Applying migrations...");
await db.Database.MigrateAsync();

Console.WriteLine("Seeding the 77 fixed community areas (idempotent)...");
await CrimeIngestion.SeedCommunityAreasAsync(db);
Console.WriteLine($"  community areas in DB: {await db.CommunityAreas.CountAsync()}");

Console.WriteLine("Replacing crime_incidents (and clearing stale scores/reports)...");
await CrimeIngestion.ReloadIncidentsAsync(db, incidents, InsertBatchSize);

Console.WriteLine();
Console.WriteLine("Crime ingestion complete.");
return 0;

static HttpClient CreateSocrataClient()
{
    var socrataAppToken = Environment.GetEnvironmentVariable("SOCRATA_APP_TOKEN");
    var client = new HttpClient
    {
        BaseAddress = new Uri("https://data.cityofchicago.org/resource/"),
        Timeout = TimeSpan.FromSeconds(60),
    };
    if (!string.IsNullOrWhiteSpace(socrataAppToken))
    {
        client.DefaultRequestHeaders.Add("X-App-Token", socrataAppToken);
    }

    return client;
}

static async Task<List<SocrataCrimeRecord>?> FetchAllPagesAsync(
    HttpClient http, string cutoffText, JsonSerializerOptions jsonOptions, int pageSize)
{
    var rawRecords = new List<SocrataCrimeRecord>();
    var offset = 0;

    while (true)
    {
        var url = CrimeIngestion.BuildPageUrl(cutoffText, pageSize, offset);
        var page = await CrimeIngestion.FetchWithRetryAsync(
            http, url, jsonOptions, maxAttempts: 4, initialDelay: TimeSpan.FromSeconds(2));
        if (page is null)
        {
            Console.Error.WriteLine("Aborting: could not fetch a page after retries.");
            return null;
        }

        rawRecords.AddRange(page);
        Console.WriteLine($"  fetched offset {offset}: {page.Count} rows (running total {rawRecords.Count})");

        if (page.Count < pageSize)
        {
            return rawRecords;
        }

        offset += pageSize;
        await Task.Delay(300);
    }
}
