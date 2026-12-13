using System.Globalization;
using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Core;
using SuperHeroOps.Data;

namespace SuperHeroOps.Ingestion.Crime;

public static class CrimeIngestion
{
    public static string BuildPageUrl(string cutoffText, int limit, int offset)
    {
        var where = Uri.EscapeDataString($"date >= '{cutoffText}'");
        var order = Uri.EscapeDataString("date,case_number");
        return $"ijzp-q8t2.json?$where={where}&$order={order}&$limit={limit}&$offset={offset}";
    }

    public static async Task<List<SocrataCrimeRecord>?> FetchWithRetryAsync(
        HttpClient http, string url, JsonSerializerOptions options, int maxAttempts, TimeSpan initialDelay)
    {
        var delay = initialDelay;

        for (var attempt = 1; attempt <= maxAttempts; attempt++)
        {
            try
            {
                using var response = await http.GetAsync(url);
                if (response.IsSuccessStatusCode)
                {
                    await using var stream = await response.Content.ReadAsStreamAsync();
                    return await JsonSerializer.DeserializeAsync<List<SocrataCrimeRecord>>(stream, options) ?? [];
                }

                var statusCode = (int)response.StatusCode;
                if (statusCode != 429 && statusCode < 500)
                {
                    Console.WriteLine($"  HTTP {statusCode} (non-transient), aborting retries.");
                    return null;
                }

                var reason = statusCode == 429 ? "rate limited" : $"HTTP {statusCode}";
                Console.WriteLine($"  {reason}, attempt {attempt}/{maxAttempts}, backing off {delay.TotalSeconds:0}s...");
            }
            catch (Exception ex) when (ex is HttpRequestException or TaskCanceledException or JsonException)
            {
                Console.WriteLine($"  {ex.GetType().Name}, attempt {attempt}/{maxAttempts}, backing off {delay.TotalSeconds:0}s...");
            }

            if (attempt < maxAttempts)
            {
                await Task.Delay(delay);
                delay *= 2;
            }
        }

        return null;
    }

    public static List<CrimeIncident> ParseIncidents(IReadOnlyList<SocrataCrimeRecord> rawRecords)
    {
        var validCommunityAreaIds = ChicagoCommunityAreas.All.Select(a => a.Id).ToHashSet();
        var incidents = new List<CrimeIncident>();
        int droppedMissingFields = 0, droppedBadDate = 0, droppedBadCommunityArea = 0;

        foreach (var record in rawRecords)
        {
            var incident = TryParseIncident(
                record, validCommunityAreaIds, ref droppedMissingFields, ref droppedBadDate, ref droppedBadCommunityArea);
            if (incident is not null)
            {
                incidents.Add(incident);
            }
        }

        Console.WriteLine();
        Console.WriteLine("Parsed pull:");
        Console.WriteLine($"  raw rows fetched:                          {rawRecords.Count}");
        Console.WriteLine($"  dropped (missing case/type/date):          {droppedMissingFields}");
        Console.WriteLine($"  dropped (unparseable date):                {droppedBadDate}");
        Console.WriteLine($"  dropped (missing/invalid community area):  {droppedBadCommunityArea}");
        Console.WriteLine($"  incidents to load:                         {incidents.Count}");
        return incidents;
    }

    public static async Task SeedCommunityAreasAsync(SuperHeroOpsDbContext db)
    {
        var existingAreaIds = (await db.CommunityAreas.Select(a => a.Id).ToListAsync()).ToHashSet();
        var newAreas = ChicagoCommunityAreas.All.Where(a => !existingAreaIds.Contains(a.Id)).ToList();
        if (newAreas.Count > 0)
        {
            db.CommunityAreas.AddRange(newAreas);
            await db.SaveChangesAsync();
        }
    }

    public static async Task ReloadIncidentsAsync(
        SuperHeroOpsDbContext db, IReadOnlyList<CrimeIncident> incidents, int insertBatchSize)
    {
        await using var transaction = await db.Database.BeginTransactionAsync();

        await db.InterventionScores.ExecuteDeleteAsync();
        await db.HeroReports.ExecuteDeleteAsync();
        await db.CrimeIncidents.ExecuteDeleteAsync();

        for (var i = 0; i < incidents.Count; i += insertBatchSize)
        {
            var batch = incidents.Skip(i).Take(insertBatchSize).ToList();
            db.CrimeIncidents.AddRange(batch);
            await db.SaveChangesAsync();
            db.ChangeTracker.Clear();
            Console.WriteLine($"  inserted {Math.Min(i + insertBatchSize, incidents.Count)}/{incidents.Count}");
        }

        await transaction.CommitAsync();
    }

    private static CrimeIncident? TryParseIncident(
        SocrataCrimeRecord r,
        HashSet<int> validCommunityAreaIds,
        ref int droppedMissingFields,
        ref int droppedBadDate,
        ref int droppedBadCommunityArea)
    {
        if (string.IsNullOrWhiteSpace(r.CaseNumber)
            || string.IsNullOrWhiteSpace(r.PrimaryType)
            || string.IsNullOrWhiteSpace(r.Date))
        {
            droppedMissingFields++;
            return null;
        }

        if (!DateTime.TryParse(r.Date, CultureInfo.InvariantCulture, DateTimeStyles.None, out var occurredAt))
        {
            droppedBadDate++;
            return null;
        }

        if (!int.TryParse(r.CommunityArea, out var communityAreaId)
            || !validCommunityAreaIds.Contains(communityAreaId))
        {
            droppedBadCommunityArea++;
            return null;
        }

        double? latitude = double.TryParse(r.Latitude, NumberStyles.Float, CultureInfo.InvariantCulture, out var lat)
            ? lat : null;
        double? longitude = double.TryParse(r.Longitude, NumberStyles.Float, CultureInfo.InvariantCulture, out var lon)
            ? lon : null;

        return new CrimeIncident
        {
            CaseNumber = r.CaseNumber,
            OccurredAt = occurredAt,
            PrimaryType = r.PrimaryType,
            Arrest = r.Arrest ?? false,
            Latitude = latitude,
            Longitude = longitude,
            CommunityAreaId = communityAreaId,
        };
    }
}
