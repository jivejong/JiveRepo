using ChuckNorrisVsTheWorld.Cli;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class IngestAndChartTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly string _csvPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.csv");
    private readonly DefeatStore _store;
    private readonly GeminiClient _gemini;

    public IngestAndChartTests()
    {
        _store = new DefeatStore($"Data Source={_dbPath}");
        _gemini = StubHttpHandler.CreateGeminiClient(req =>
        {
            using var doc = System.Text.Json.JsonDocument.Parse(req.Content!.ReadAsStringAsync().GetAwaiter().GetResult());
            int count = doc.RootElement.GetProperty("requests").GetArrayLength();
            return new { embeddings = Enumerable.Range(0, count).Select(_ => new { values = new[] { 1f, 0f } }).ToArray() };
        }, out _);
    }

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
        if (File.Exists(_csvPath)) File.Delete(_csvPath);
    }

    private async Task<string> WriteSampleCsvAsync(int count)
    {
        var lines = new List<string> { "OpponentName,OpponentDescription,Category,DefeatDate,MethodOfDefeat,TimeToDefeatMs,OutcomeSummary" };
        for (int i = 0; i < count; i++)
            lines.Add($"Opponent {i},Desc {i},Nature,2020-01-01,Roundhouse Kick,10,Chuck defeated Opponent {i}.");
        await File.WriteAllLinesAsync(_csvPath, lines);
        return _csvPath;
    }

    private async Task<List<DefeatRecord>> ReadSeededRowsAsync(int count)
    {
        var rows = new List<DefeatRecord>();
        for (int i = 0; i < count; i++)
        {
            var row = await _store.FindByNormalizedNameAsync(DefeatRecord.NormalizeName($"Opponent {i}"));
            rows.Add(Assert.IsType<DefeatRecord>(row));
        }

        return rows;
    }

    [Fact]
    public async Task R001_IngestLoadsEverySeedRowAndChartTotalsN()
    {
        var result = await new IngestRunner(_store, _gemini).RunAsync(await WriteSampleCsvAsync(4));
        var counts = await _store.GetCategoryCountsAsync();

        Assert.True(result.Inserted);
        Assert.Equal(4, await _store.GetCountAsync());
        Assert.Equal(4, counts.Sum(c => c.Count));
    }

    [Fact]
    public async Task R002_SecondIngestStopsWithAlreadySeededMessageAndUnchangedCount()
    {
        var runner = new IngestRunner(_store, _gemini);
        await runner.RunAsync(await WriteSampleCsvAsync(3));

        var second = await runner.RunAsync(_csvPath);

        Assert.False(second.Inserted);
        Assert.Contains("already seeded", second.Message, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(3, await _store.GetCountAsync());
    }

    [Fact]
    public async Task R003_SeededRecordsStartWithZeroChallengeCount()
    {
        await new IngestRunner(_store, _gemini).RunAsync(await WriteSampleCsvAsync(3));
        var rows = await ReadSeededRowsAsync(3);

        Assert.All(rows, r => Assert.Equal(0, r.ChallengeCount));
    }

    [Fact]
    public async Task R021_CategoryChartCountsAllSevenCategoriesIncludingZeros()
    {
        await _store.InitializeAsync();
        var records = Enumerable.Range(0, 10).Select(i => new DefeatRecord(0, $"N{i}", $"n{i}", "", "Nature", "2020-01-01", "Kick", 1, "Win", 0, "CanonicalSeed"))
            .Concat(Enumerable.Range(0, 5).Select(i => new DefeatRecord(0, $"P{i}", $"p{i}", "", "Physics", "2020-01-01", "Kick", 1, "Win", 0, "CanonicalSeed")))
            .ToArray();
        await _store.InsertBatchAsync(records);

        var counts = (await _store.GetCategoryCountsAsync()).ToDictionary(c => c.Category, c => c.Count);

        Assert.Equal(7, counts.Count);
        Assert.Equal(10, counts["Nature"]);
        Assert.Equal(5, counts["Physics"]);
        foreach (string zeroCat in new[] { "Pop Culture", "History", "Technology", "Mythology", "Everyday" })
            Assert.Equal(0, counts[zeroCat]);
    }

    [Fact]
    public async Task R028_SeededRecordsCarryCanonicalSeedSourceTag()
    {
        await new IngestRunner(_store, _gemini).RunAsync(await WriteSampleCsvAsync(2));
        var rows = await ReadSeededRowsAsync(2);

        Assert.All(rows, r => Assert.Equal("CanonicalSeed", r.Source));
    }
}
