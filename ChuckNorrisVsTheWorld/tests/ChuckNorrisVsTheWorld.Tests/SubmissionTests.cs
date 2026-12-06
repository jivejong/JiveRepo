using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class SubmissionTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly DefeatStore _store;
    private readonly SubmissionPipeline _pipeline;

    public SubmissionTests()
    {
        _store = new DefeatStore($"Data Source={_dbPath}");
        var gemini = StubHttpHandler.CreateGeminiClient(_ => new { embedding = new { values = new[] { 0f, 1f } } }, out _);
        var content = new ContentStore(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));
        _pipeline = new SubmissionPipeline(
            new Matcher(_store, gemini),
            _store,
            StubHttpHandler.CreateEmptyJokeSourceClient(content),
            gemini,
            new RecordValidator(content.LoadForbiddenWords()),
            content,
            new DashboardState());
    }

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
    }

    private async Task SeedHurricaneAsync(int challengeCount = 0)
    {
        await _store.InitializeAsync();
        await _store.InsertBatchAsync([
            new DefeatRecord(0, "A Category 5 Hurricane", DefeatRecord.NormalizeName("A Category 5 Hurricane"),
                "A cyclone", "Nature", "2005-08-29", "Roundhouse Kick", 120,
                "Chuck Norris kicked the hurricane into a breeze.", challengeCount, "CanonicalSeed")
        ]);
    }

    [Theory]
    [InlineData("")]
    [InlineData("   ")]
    [InlineData("\t\r\n")]
    public async Task R004_EmptyOrWhitespaceNameReturnsErrorWithoutDbChange(string invalidName)
    {
        await SeedHurricaneAsync();

        var result = await _pipeline.SubmitAsync(new SubmissionInput(invalidName));

        Assert.False(string.IsNullOrWhiteSpace(result.ErrorMessage));
        Assert.Null(result.Outcome);
        Assert.Equal(1, await _store.GetCountAsync());
        Assert.Equal(0, (await _store.FindByNormalizedNameAsync(DefeatRecord.NormalizeName("A Category 5 Hurricane")))!.ChallengeCount);
    }

    [Theory]
    [InlineData("A Category 5 Hurricane")]
    [InlineData("  a   category 5   hurricane  ")]
    public async Task R004_R005_ExactNormalizedMatchReturnsExistingOutcomeWithoutInsert(string submittedName)
    {
        await SeedHurricaneAsync();

        var result = await _pipeline.SubmitAsync(new SubmissionInput(submittedName));

        Assert.NotNull(result.Outcome);
        Assert.Equal("Chuck Norris kicked the hurricane into a breeze.", result.Outcome.OutcomeSummary);
        Assert.Equal(1, await _store.GetCountAsync());
    }

    [Fact]
    public async Task R033_ExactMatchWorksWhileHostedModelIsUnreachable()
    {
        await SeedHurricaneAsync(challengeCount: 2);
        var offlineGemini = new GeminiClient(
            new HttpClient(new StubHttpHandler(_ => throw new HttpRequestException("offline"))) { BaseAddress = new Uri(GeminiClient.BaseUrl) },
            "test-key");
        var content = new ContentStore(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));
        var offlinePipeline = new SubmissionPipeline(
            new Matcher(_store, offlineGemini),
            _store,
            StubHttpHandler.CreateEmptyJokeSourceClient(content),
            offlineGemini,
            new RecordValidator(content.LoadForbiddenWords()),
            content,
            new DashboardState());

        var result = await offlinePipeline.SubmitAsync(new SubmissionInput("a category 5 hurricane"));

        Assert.Null(result.ErrorMessage);
        Assert.NotNull(result.Outcome);
        Assert.Equal("Chuck Norris kicked the hurricane into a breeze.", result.Outcome.OutcomeSummary);
        Assert.Equal(3, result.Outcome.ChallengeCount);
    }

    [Fact]
    public async Task R006_MatchIncrementsChallengeCountAndPersistsAcrossRestart()
    {
        await SeedHurricaneAsync(challengeCount: 2);

        var result = await _pipeline.SubmitAsync(new SubmissionInput("A Category 5 Hurricane"));

        Assert.NotNull(result.Outcome);
        Assert.Equal(3, result.Outcome.ChallengeCount);

        var reopenedStore = new DefeatStore($"Data Source={_dbPath}");
        var persisted = await reopenedStore.FindByNormalizedNameAsync(DefeatRecord.NormalizeName("A Category 5 Hurricane"));
        Assert.NotNull(persisted);
        Assert.Equal(3, persisted.ChallengeCount);
    }
}
