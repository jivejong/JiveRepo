using System.Text.Json;
using ChuckNorrisVsTheWorld.Cli;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class EmbeddingAndMatcherTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly string _csvPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.csv");
    private readonly DefeatStore _store;

    public EmbeddingAndMatcherTests() => _store = new DefeatStore($"Data Source={_dbPath}");

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
        if (File.Exists(_csvPath)) File.Delete(_csvPath);
    }

    private async Task IngestTwoRowsAsync(float[] firstVec, float[] secondVec)
    {
        await File.WriteAllLinesAsync(_csvPath, [
            "OpponentName,OpponentDescription,Category,DefeatDate,MethodOfDefeat,TimeToDefeatMs,OutcomeSummary",
            "A Category 5 Hurricane,Cyclone,Nature,2005-08-29,Roundhouse Kick,120,Chuck stopped the storm.",
            "The Speed of Light,Speed limit,Physics,1985-11-05,Roundhouse Kick,-500,Chuck arrived early."
        ]);
        var gemini = StubHttpHandler.CreateGeminiClient(_ => new
        {
            embeddings = new[] { new { values = firstVec }, new { values = secondVec } }
        }, out _);
        await new IngestRunner(_store, gemini).RunAsync(_csvPath);
    }

    private SubmissionPipeline CreatePipeline(Clients.IGeminiClient gemini)
    {
        var content = new ContentStore(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));
        return new SubmissionPipeline(
            new Matcher(_store, gemini),
            _store,
            StubHttpHandler.CreateEmptyJokeSourceClient(content),
            gemini,
            new RecordValidator(content.LoadForbiddenWords()),
            content,
            new DashboardState());
    }

    [Fact]
    public async Task R005_ExactMatchBypassesGeminiApi()
    {
        await IngestTwoRowsAsync([1f, 0f], [0f, 1f]);
        var gemini = StubHttpHandler.CreateGeminiClient(_ => new { embedding = new { values = new[] { 1f, 0f } } }, out var handler);
        var pipeline = CreatePipeline(gemini);

        var result = await pipeline.SubmitAsync(new SubmissionInput("a category 5 hurricane"));

        Assert.NotNull(result.Outcome);
        Assert.Equal(0, handler.CallCount);
    }

    [Theory]
    [InlineData(0.95f, 0.31f, true)]
    [InlineData(0.40f, 0.91f, false)]
    public async Task R005_R006_SemanticCosineMatchesAtOrAboveThresholdAndMissesBelow(float qx, float qy, bool expectHit)
    {
        await IngestTwoRowsAsync([1f, 0f], [0f, 0f]);
        var gemini = StubHttpHandler.CreateGeminiClient(req =>
        {
            if (req.RequestUri!.AbsolutePath.EndsWith(":generateContent", StringComparison.Ordinal))
            {
                string payload = JsonSerializer.Serialize(new GeneratedDefeatDto("Generated cyclone", "Nature", "Death Stare", 10, "Chuck stared it down."));
                return new { candidates = new[] { new { content = new { parts = new[] { new { text = payload } } } } } };
            }

            return new { embedding = new { values = new[] { qx, qy } } };
        }, out var handler);
        var pipeline = CreatePipeline(gemini);

        var result = await pipeline.SubmitAsync(new SubmissionInput("Category Five Tropical Cyclone"));

        Assert.NotNull(result.Outcome);
        Assert.Equal(expectHit ? 1 : 3, handler.CallCount);
        Assert.Equal(expectHit ? "Chuck stopped the storm." : "Chuck stared it down.", result.Outcome.OutcomeSummary);
        Assert.Equal(expectHit ? 2 : 3, await _store.GetCountAsync());
        Assert.Equal(expectHit ? 1 : 0, (await _store.GetAllAsync())[0].ChallengeCount);
    }
}
