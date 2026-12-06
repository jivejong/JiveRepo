using System.Globalization;
using System.Text.Json;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class MissGenerationTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly DefeatStore _store;

    public MissGenerationTests() => _store = new DefeatStore($"Data Source={_dbPath}");

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
    }

    private (SubmissionPipeline Pipeline, DashboardState Dashboard, StubHttpHandler Handler) CreatePipeline(GeneratedDefeatDto generated)
    {
        var gemini = StubHttpHandler.CreateGeminiClient(req =>
        {
            if (req.RequestUri!.AbsolutePath.EndsWith(":generateContent", StringComparison.Ordinal))
            {
                string json = JsonSerializer.Serialize(generated);
                return new { candidates = new[] { new { content = new { parts = new[] { new { text = json } } } } } };
            }

            return new { embedding = new { values = new[] { 0.5f, 0.5f } } };
        }, out var handler);

        var content = new ContentStore(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));
        var dashboard = new DashboardState();
        var pipeline = new SubmissionPipeline(
            new Matcher(_store, gemini),
            _store,
            StubHttpHandler.CreateEmptyJokeSourceClient(content),
            gemini,
            new RecordValidator(content.LoadForbiddenWords()),
            content,
            dashboard);
        return (pipeline, dashboard, handler);
    }

    [Fact]
    public async Task R007_R010_R011_R028_MissGeneratesValidRecordPersistsAndNotifiesDashboard()
    {
        await _store.InitializeAsync();
        var (pipeline, dashboard, _) = CreatePipeline(new(
            "Possessed financial workbook",
            "Technology",
            "Roundhouse Kick",
            250,
            "Chuck Norris roundhouse-kicked the haunted spreadsheet into plain text."));

        int notifications = 0;
        dashboard.Changed += () => notifications++;

        var result = await pipeline.SubmitAsync(new SubmissionInput("A Haunted Spreadsheet"));

        Assert.Null(result.ErrorMessage);
        Assert.NotNull(result.Outcome);
        Assert.Equal("Technology", result.Outcome.Category);
        Assert.Equal(DateOnly.FromDateTime(DateTime.Today).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture), result.Outcome.DefeatDate);
        Assert.Equal(1, result.Outcome.ChallengeCount);
        Assert.Equal(1, notifications);

        var reopened = new DefeatStore($"Data Source={_dbPath}");
        Assert.Equal(1, await reopened.GetCountAsync());
        var stored = await reopened.FindByNormalizedNameAsync(DefeatRecord.NormalizeName("A Haunted Spreadsheet"));
        Assert.Equal("Possessed financial workbook", stored!.OpponentDescription);
        Assert.Equal("LlmGenerated", stored.Source);
        Assert.Equal(1, (await reopened.GetCategoryCountsAsync()).Single(c => c.Category == "Technology").Count);
    }

    [Fact]
    public async Task R004_R007_MissKeepsTypedDescriptionInsteadOfGeneratedOne()
    {
        await _store.InitializeAsync();
        var (pipeline, _, _) = CreatePipeline(new(
            "Possessed financial workbook",
            "Technology",
            "Roundhouse Kick",
            250,
            "Chuck Norris roundhouse-kicked the haunted spreadsheet into plain text."));

        var result = await pipeline.SubmitAsync(new SubmissionInput("A Haunted Spreadsheet", "  My own typed description  "));

        Assert.Null(result.ErrorMessage);
        var stored = await _store.FindByNormalizedNameAsync(DefeatRecord.NormalizeName("A Haunted Spreadsheet"));
        Assert.Equal("My own typed description", stored!.OpponentDescription);
    }

    [Theory]
    [InlineData("Magic", 100, "Chuck defeated it.", "Category", false)]
    [InlineData("Technology", 3500, "Chuck defeated it.", "TimeToDefeatMs", false)]
    [InlineData("Technology", 100, "Chuck struggles briefly before winning.", "Dominance", true)]
    public async Task R008_R009_InvalidOrForbiddenGeneratedRecordIsRejectedWithoutWriteOrRetry(
        string category, int timeMs, string summary, string expectedText, bool isDominance)
    {
        await _store.InitializeAsync();
        var (pipeline, dashboard, handler) = CreatePipeline(new("Evil grid", category, "Roundhouse Kick", timeMs, summary));

        int notifications = 0;
        dashboard.Changed += () => notifications++;

        var result = await pipeline.SubmitAsync(new SubmissionInput("A Haunted Spreadsheet"));

        Assert.Null(result.Outcome);
        Assert.Contains(expectedText, result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
        Assert.Equal(0, await _store.GetCountAsync());
        Assert.Equal(0, notifications);
        Assert.Equal(1, handler.CallCount);
        if (isDominance) Assert.Contains("Dominance check failed", result.ErrorMessage);
    }
}
