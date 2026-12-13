using System.Net;
using System.Text;
using System.Text.Json;
using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Core;
using SuperHeroOps.Data;
using SuperHeroOps.Data.Configuration;
using SuperHeroOps.Ingestion.Crime;

namespace SuperHeroOps.Integration.Tests;

[Collection("Postgres")]
public sealed class IngestionAndConfigTests(PostgresTestFixture fixture)
{
    [Fact]
    public async Task R008_CrimeIngestion_ReloadsAtomicallyAndClearsStaleSyntheticRows()
    {
        var hero = PostgresTestFixture.MakeHero(70, "Batman");
        await fixture.ResetDataAsync(seedAreas: true, hero);

        await using (var setupDb = await fixture.DbFactory.CreateDbContextAsync())
        {
            setupDb.CrimeIncidents.Add(new CrimeIncident
            {
                CaseNumber = "OLD-1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56,
            });
            setupDb.InterventionScores.Add(new InterventionScore
            {
                CommunityAreaId = 56, HeroId = 70, CrimeCategory = "Property", NormalizedScore = 80, ProjectedEffectPercent = 32, ComputedAt = DateTime.UtcNow,
            });
            setupDb.HeroReports.Add(new HeroReport
            {
                CommunityAreaId = 56, HeroId = 70, RiskAssessment = "old", PredictedImpactNarrative = "old", Recommendation = "old", GeneratedAt = DateTime.UtcNow,
            });
            await setupDb.SaveChangesAsync();
        }

        var raw = new List<SocrataCrimeRecord>
        {
            new() { CaseNumber = "NEW-1", Date = "2026-12-01T10:00:00.000", PrimaryType = "BATTERY", CommunityArea = "56", Arrest = true },
            new() { CaseNumber = "DROP-BAD-AREA", Date = "2026-12-01T10:00:00.000", PrimaryType = "THEFT", CommunityArea = "999", Arrest = false },
            new() { CaseNumber = "", Date = "2026-12-01T10:00:00.000", PrimaryType = "THEFT", CommunityArea = "56" },
        };

        var parsed = CrimeIngestion.ParseIncidents(raw);
        await using (var reloadDb = await fixture.DbFactory.CreateDbContextAsync())
        {
            await CrimeIngestion.ReloadIncidentsAsync(reloadDb, parsed, insertBatchSize: 2000);
        }

        await using var verifyDb = await fixture.DbFactory.CreateDbContextAsync();
        Assert.Equal(77, await verifyDb.CommunityAreas.CountAsync());
        var loaded = await verifyDb.CrimeIncidents.ToListAsync();
        Assert.Single(loaded);
        Assert.Equal("NEW-1", loaded[0].CaseNumber);
        Assert.Equal(0, await verifyDb.InterventionScores.CountAsync());
        Assert.Equal(0, await verifyDb.HeroReports.CountAsync());
    }

    [Fact]
    public async Task R008_CrimeIngestion_RollsBackTransactionOnBatchWriteFailure()
    {
        var hero = PostgresTestFixture.MakeHero(70, "Batman");
        await fixture.ResetDataAsync(seedAreas: true, hero);

        await using (var setupDb = await fixture.DbFactory.CreateDbContextAsync())
        {
            setupDb.CrimeIncidents.Add(new CrimeIncident
            {
                CaseNumber = "PRIOR-1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56,
            });
            setupDb.InterventionScores.Add(new InterventionScore
            {
                CommunityAreaId = 56, HeroId = 70, CrimeCategory = "Property", NormalizedScore = 80, ProjectedEffectPercent = 32, ComputedAt = DateTime.UtcNow,
            });
            await setupDb.SaveChangesAsync();
        }

        var failingBatch = new List<CrimeIncident>
        {
            new() { CaseNumber = "OK-1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56 },
            new() { CaseNumber = "BAD-FK", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 999 },
        };

        await using (var reloadDb = await fixture.DbFactory.CreateDbContextAsync())
        {
            await Assert.ThrowsAsync<DbUpdateException>(() =>
                CrimeIngestion.ReloadIncidentsAsync(reloadDb, failingBatch, insertBatchSize: 1));
        }

        await using var verifyDb = await fixture.DbFactory.CreateDbContextAsync();
        var incidents = await verifyDb.CrimeIncidents.ToListAsync();
        Assert.Single(incidents);
        Assert.Equal("PRIOR-1", incidents[0].CaseNumber);
        Assert.Equal(1, await verifyDb.InterventionScores.CountAsync());
    }

    [Fact]
    public async Task R008_FetchWithRetryAsync_HandlesTransientJsonAnd4xxWithoutTrailingSleep()
    {
        var options = new JsonSerializerOptions { PropertyNameCaseInsensitive = true };

        var transientHandler = new StubHttpMessageHandler((_, attempt) => attempt == 1
            ? new HttpResponseMessage(HttpStatusCode.ServiceUnavailable)
            : new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent("""[{"case_number":"C1"}]""", Encoding.UTF8, "application/json"),
            });
        using var transientClient = new HttpClient(transientHandler) { BaseAddress = new Uri("https://example.test/") };
        var transientResult = await CrimeIngestion.FetchWithRetryAsync(transientClient, "q", options, 4, TimeSpan.Zero);
        Assert.NotNull(transientResult);
        Assert.Equal(2, transientHandler.CallCount);

        var badJsonHandler = new StubHttpMessageHandler((_, attempt) => attempt == 1
            ? new HttpResponseMessage(HttpStatusCode.OK) { Content = new StringContent("{bad", Encoding.UTF8, "application/json") }
            : new HttpResponseMessage(HttpStatusCode.OK) { Content = new StringContent("[]", Encoding.UTF8, "application/json") });
        using var jsonClient = new HttpClient(badJsonHandler) { BaseAddress = new Uri("https://example.test/") };
        var jsonResult = await CrimeIngestion.FetchWithRetryAsync(jsonClient, "q", options, 4, TimeSpan.Zero);
        Assert.NotNull(jsonResult);
        Assert.Equal(2, badJsonHandler.CallCount);

        var clientErrHandler = new StubHttpMessageHandler((_, _) => new HttpResponseMessage(HttpStatusCode.NotFound));
        using var errClient = new HttpClient(clientErrHandler) { BaseAddress = new Uri("https://example.test/") };
        var errResult = await CrimeIngestion.FetchWithRetryAsync(errClient, "q", options, 4, TimeSpan.Zero);
        Assert.Null(errResult);
        Assert.Equal(1, clientErrHandler.CallCount);
    }

    [Fact]
    public void R009_EnvFileLoader_PreservesShellEnvAndEnvExampleDocumentsAllVars()
    {
        const string presetKey = "SUPERHEROOPS_TEST_PRESET";
        const string unsetKey = "SUPERHEROOPS_TEST_UNSET";
        var tempFile = Path.GetTempFileName();
        try
        {
            Environment.SetEnvironmentVariable(presetKey, "from-shell");
            Environment.SetEnvironmentVariable(unsetKey, null);
            File.WriteAllText(tempFile, $"{presetKey}=from-file\n{unsetKey}=\"from-env-file\"\n");

            EnvFileLoader.LoadFromFile(tempFile);

            Assert.Equal("from-shell", Environment.GetEnvironmentVariable(presetKey));
            Assert.Equal("from-env-file", Environment.GetEnvironmentVariable(unsetKey));
        }
        finally
        {
            Environment.SetEnvironmentVariable(presetKey, null);
            Environment.SetEnvironmentVariable(unsetKey, null);
            File.Delete(tempFile);
        }

        var dir = new DirectoryInfo(AppContext.BaseDirectory);
        while (dir is not null && !File.Exists(Path.Combine(dir.FullName, "SuperHeroOps.slnx")))
        {
            dir = dir.Parent;
        }
        Assert.NotNull(dir);
        var exampleText = File.ReadAllText(Path.Combine(dir!.FullName, ".env.example"));
        Assert.Contains("SUPERHERO_API_TOKEN", exampleText);
        Assert.Contains("GEMINI_API_KEY", exampleText);
        Assert.Contains("GEMINI_MODEL", exampleText);
        Assert.Contains("SOCRATA_APP_TOKEN", exampleText);
        Assert.Contains("SUPERHEROOPS_DB_CONNECTION", exampleText);
    }

    [Fact]
    public async Task R010_HeroSeedLoader_Seeds566HeroesIdempotently()
    {
        await fixture.ResetDataAsync(seedAreas: false);

        await using (var db = await fixture.DbFactory.CreateDbContextAsync())
        {
            Assert.Equal(566, await HeroSeedLoader.LoadIfEmptyAsync(db));
            Assert.Equal(0, await HeroSeedLoader.LoadIfEmptyAsync(db));
        }

        await using var verifyDb = await fixture.DbFactory.CreateDbContextAsync();
        Assert.Equal(566, await verifyDb.Heroes.CountAsync());
    }
}
