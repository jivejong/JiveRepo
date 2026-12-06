using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class AnalyticsChartTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly DefeatStore _store;

    public AnalyticsChartTests() => _store = new DefeatStore($"Data Source={_dbPath}");

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
    }

    private static DefeatRecord Row(string name, string date, int ms) =>
        new(0, name, DefeatRecord.NormalizeName(name), "desc", "Nature", date, "Roundhouse Kick", ms, "Chuck won.", 0, "CanonicalSeed");

    [Fact]
    public async Task R026_GetDefeatsByYearGroupsAndOrdersAscending()
    {
        await _store.InitializeAsync();
        Assert.Empty(await _store.GetDefeatsByYearAsync());

        await _store.InsertBatchAsync([
            Row("Opp A", "2026-01-10", 100),
            Row("Opp B", "1985-04-01", 200),
            Row("Opp C", "1985-08-12", 300),
            Row("Opp D", "2026-11-20", 400),
            Row("Opp E", "1985-12-31", 500)
        ]);

        var years = await _store.GetDefeatsByYearAsync();
        Assert.Equal([new YearCount(1985, 3), new YearCount(2026, 2)], years);
    }

    [Fact]
    public async Task R027_GetTimeToDefeatBucketsEnforcesHalfOpenAndUpperClosedBoundaries()
    {
        await _store.InitializeAsync();
        await _store.InsertBatchAsync([
            Row("Preemptive 1", "2020-01-01", -500),
            Row("Preemptive 2", "2020-01-02", -200),
            Row("Boundary Zero", "2020-01-03", 0),
            Row("Mid Range", "2020-01-04", 1200),
            Row("Upper Bound", "2020-01-05", 3000)
        ]);

        var buckets = await _store.GetTimeToDefeatBucketsAsync();
        Assert.Equal(
        [
            new BucketCount("-500 to 0", 2),
            new BucketCount("0 to 500", 1),
            new BucketCount("500 to 1000", 0),
            new BucketCount("1000 to 1500", 1),
            new BucketCount("1500 to 2000", 0),
            new BucketCount("2000 to 2500", 0),
            new BucketCount("2500 to 3000", 1)
        ], buckets);
    }
}
