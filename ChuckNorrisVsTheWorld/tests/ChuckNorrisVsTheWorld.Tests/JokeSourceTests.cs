using System.Globalization;
using System.Net;
using System.Text.Json;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class JokeSourceTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly DefeatStore _store;
    private readonly ContentStore _content = new(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));

    public JokeSourceTests() => _store = new DefeatStore($"Data Source={_dbPath}");

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
    }

    private (SubmissionPipeline Pipeline, DashboardState Dashboard, StubHttpHandler GeminiHandler) CreatePipeline(
        Func<HttpRequestMessage, Task<HttpResponseMessage>> jokeResponder)
    {
        var gemini = StubHttpHandler.CreateGeminiClient(req =>
        {
            if (req.RequestUri!.AbsolutePath.EndsWith(":generateContent", StringComparison.Ordinal))
            {
                string body = req.Content!.ReadAsStringAsync().GetAwaiter().GetResult();
                object dto = body.Contains("CanonicalJokeOutcome:", StringComparison.Ordinal)
                    ? new JokeEnrichmentDto("Weighted sphere", "Everyday", "Roundhouse Kick", 150)
                    : new GeneratedDefeatDto("Generated opponent", "Everyday", "Roundhouse Kick", 200, "Chuck Norris defeated it instantly.");
                return new { candidates = new[] { new { content = new { parts = new[] { new { text = JsonSerializer.Serialize(dto) } } } } } };
            }

            return new { embedding = new { values = new[] { 0.5f, 0.5f } } };
        }, out var geminiHandler);

        var dashboard = new DashboardState();
        var pipeline = new SubmissionPipeline(
            new Matcher(_store, gemini),
            _store,
            StubHttpHandler.CreateJokeSourceClient(jokeResponder, _content),
            gemini,
            new RecordValidator(_content.LoadForbiddenWords()),
            _content,
            dashboard);
        return (pipeline, dashboard, geminiHandler);
    }

    [Fact]
    public async Task R022_R028_UsableJokeEnrichesAndPersistsAsApiCanon()
    {
        await _store.InitializeAsync();
        const string joke = "Chuck Norris once bowled a 300 using a marble and a Bowling Ball.";
        var (pipeline, dashboard, _) = CreatePipeline(_ => Task.FromResult(StubHttpHandler.JsonOk(new
        {
            result = new[] { new { value = joke, categories = Array.Empty<string>() } }
        })));

        int notifications = 0;
        dashboard.Changed += () => notifications++;
        var result = await pipeline.SubmitAsync(new SubmissionInput("Bowling Ball"));

        Assert.Null(result.ErrorMessage);
        Assert.NotNull(result.Outcome);
        Assert.Equal(joke, result.Outcome.OutcomeSummary);
        Assert.Equal(DateOnly.FromDateTime(DateTime.Today).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture), result.Outcome.DefeatDate);
        Assert.Equal(1, result.Outcome.ChallengeCount);
        Assert.Equal(1, notifications);

        var reopened = new DefeatStore($"Data Source={_dbPath}");
        Assert.Equal(1, await reopened.GetCountAsync());
        var stored = await reopened.FindByNormalizedNameAsync(DefeatRecord.NormalizeName("Bowling Ball"));
        Assert.Equal("ApiCanon", stored!.Source);
    }

    [Theory]
    [InlineData("explicit")]
    [InlineData("blocked")]
    [InlineData("error")]
    [InlineData("timeout")]
    [InlineData("empty")]
    public async Task R022_R023_R025_ExcludedOrFailedJokeSourceFallsBackSilentlyToGeneration(string mode)
    {
        await _store.InitializeAsync();
        var (pipeline, _, _) = CreatePipeline(_ => mode switch
        {
            "explicit" => Task.FromResult(StubHttpHandler.JsonOk(new { result = new[] { new { value = "Explicit joke", categories = new[] { "explicit" } } } })),
            "blocked" => Task.FromResult(StubHttpHandler.JsonOk(new { result = new[] { new { value = "What the shit happened", categories = Array.Empty<string>() } } })),
            "error" => Task.FromResult(new HttpResponseMessage(HttpStatusCode.InternalServerError)),
            "timeout" => Task.FromException<HttpResponseMessage>(new TaskCanceledException("Timed out")),
            _ => Task.FromResult(StubHttpHandler.JsonOk(new { result = Array.Empty<object>() }))
        });

        var result = await pipeline.SubmitAsync(new SubmissionInput("Bowling Ball"));

        Assert.Null(result.ErrorMessage);
        Assert.NotNull(result.Outcome);
        Assert.Equal("Chuck Norris defeated it instantly.", result.Outcome.OutcomeSummary);
        Assert.Equal(1, await _store.GetCountAsync());
        Assert.Equal("LlmGenerated", (await _store.FindByNormalizedNameAsync(DefeatRecord.NormalizeName("Bowling Ball")))!.Source);
    }

    [Fact]
    public async Task R024_JokeBasedRecordFailingDominanceCheckIsRejectedWithoutWrite()
    {
        await _store.InitializeAsync();
        var (pipeline, dashboard, geminiHandler) = CreatePipeline(_ => Task.FromResult(StubHttpHandler.JsonOk(new
        {
            result = new[] { new { value = "Chuck Norris never loses a bowling match.", categories = Array.Empty<string>() } }
        })));

        int notifications = 0;
        dashboard.Changed += () => notifications++;
        var result = await pipeline.SubmitAsync(new SubmissionInput("Bowling Ball"));

        Assert.Null(result.Outcome);
        Assert.Contains("Dominance check failed", result.ErrorMessage);
        Assert.Equal(0, await _store.GetCountAsync());
        Assert.Equal(0, notifications);
        Assert.Equal(1, geminiHandler.CallCount);
    }
}
