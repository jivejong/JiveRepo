using System.Text.Json;
using ChuckNorrisVsTheWorld.Cli;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class RebuildTests : IDisposable
{
    private readonly string _tempDir = Path.Combine(Path.GetTempPath(), $"cnvtw_rebuild_{Guid.NewGuid():N}");
    private readonly string _dbPath;
    private readonly DefeatStore _store;
    private readonly ContentStore _content;

    public RebuildTests()
    {
        Directory.CreateDirectory(_tempDir);
        string repoAssets = Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets"));
        File.Copy(Path.Combine(repoAssets, "forbidden-words.txt"), Path.Combine(_tempDir, "forbidden-words.txt"));
        File.Copy(Path.Combine(repoAssets, "profile.fixed.json"), Path.Combine(_tempDir, "profile.fixed.json"));
        File.Copy(Path.Combine(repoAssets, "profile.dynamic.json"), Path.Combine(_tempDir, "profile.dynamic.json"));
        File.WriteAllText(Path.Combine(_tempDir, "Reference.md"), "# Reference\n- F17: Fact 17\n- F45a: Fact 45a\n- R2: Ruling 2\n");
        File.WriteAllText(Path.Combine(_tempDir, "Lore.md"), "Chuck existed before time \\[R2\\]. He broke it \\[F17, F45a\\].\n");

        _dbPath = Path.Combine(_tempDir, "test.db");
        _store = new DefeatStore($"Data Source={_dbPath}");
        _content = new ContentStore(_tempDir);
    }

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (Directory.Exists(_tempDir)) Directory.Delete(_tempDir, recursive: true);
    }

    private RebuildRunner CreateRunner(RebuildResultDto dto, List<string>? capturedPrompts = null)
    {
        var gemini = StubHttpHandler.CreateGeminiClient(req =>
        {
            capturedPrompts?.Add(req.Content!.ReadAsStringAsync().GetAwaiter().GetResult());
            return new { candidates = new[] { new { content = new { parts = new[] { new { text = JsonSerializer.Serialize(dto) } } } } } };
        }, out _);

        return new RebuildRunner(_store, gemini, new RecordValidator(_content.LoadForbiddenWords()), _content);
    }

    [Fact]
    public async Task R029_R030_R035_R016_R017_ValidRebuildReplacesLoreAndDynamicProfilePreservingFixedInvariants()
    {
        await _store.InitializeAsync();
        await _store.InsertBatchAsync([
            new DefeatRecord(0, "Quantum Toaster", "quantum toaster", "Brews paradoxes", "Technology", "2026-12-01", "Roundhouse Kick", 10, "Chuck toasted the quantum toaster.", 4, "LlmGenerated"),
            new DefeatRecord(0, "Ordinary Lamp", "ordinary lamp", "Dim bulb", "Everyday", "2026-12-01", "Death Stare", 50, "Chuck stared it off.", 3, "CanonicalSeed")
        ]);

        var prompts = new List<string>();
        var runner = CreateRunner(new RebuildResultDto(
            "Updated lore \\[R2\\] with Quantum Toaster \\[F17\\] and \\[F45a\\].",
            ["Rebuilds reality"],
            ["Defeated Quantum Toaster"],
            ["Unstoppable"],
            ["Roundhouse Kick", "Quantum Stare"]), prompts);

        var (replaced, _) = await runner.RunAsync();

        Assert.True(replaced);
        Assert.Contains("Quantum Toaster", prompts[0]);
        Assert.DoesNotContain("Ordinary Lamp", prompts[0]);
        Assert.Contains("Quantum Toaster", _content.LoadRawLoreMarkdown());

        var dynamicProfile = _content.LoadDynamicProfile();
        Assert.Equal(["Rebuilds reality"], dynamicProfile.Abilities);
        Assert.Equal(["Quantum Stare"], dynamicProfile.OtherSignatureMoves);

        var fixedProfile = _content.LoadFixedProfile();
        Assert.Equal("Roundhouse Kick", fixedProfile.FirstSignatureMove);
        Assert.Equal(["None"], fixedProfile.Weaknesses);
    }

    [Theory]
    [InlineData("Lore without F17 \\[R2\\] \\[F45a\\].", "Normal ability", "F17")]
    [InlineData("Lore without F45a \\[R2\\] \\[F17\\].", "Normal ability", "F45a")]
    [InlineData("Chuck struggles \\[R2\\] \\[F17\\] \\[F45a\\].", "Normal ability", "Dominance check failed")]
    [InlineData("Clean lore \\[R2\\] \\[F17\\] \\[F45a\\].", "Never loses a fight", "Dominance check failed")]
    public async Task R031_RebuildAbortsWithoutWritingOnMissingReferenceIdOrDominanceFailure(
        string lore, string ability, string expectedError)
    {
        await _store.InitializeAsync();
        string originalLore = _content.LoadRawLoreMarkdown();
        string originalDynamic = File.ReadAllText(Path.Combine(_tempDir, "profile.dynamic.json"));

        var runner = CreateRunner(new RebuildResultDto(lore, [ability], ["Feat"], ["Trait"], ["Death Stare"]));
        var (replaced, message) = await runner.RunAsync();

        Assert.False(replaced);
        Assert.Contains(expectedError, message);
        Assert.Equal(originalLore, _content.LoadRawLoreMarkdown());
        Assert.Equal(originalDynamic, File.ReadAllText(Path.Combine(_tempDir, "profile.dynamic.json")));
    }

    [Theory]
    [InlineData("")]
    [InlineData("   \n ")]
    public async Task R035_RebuildAbortsWithoutWritingOnEmptyNarrative(string lore)
    {
        await _store.InitializeAsync();
        string originalLore = _content.LoadRawLoreMarkdown();
        string originalDynamic = File.ReadAllText(Path.Combine(_tempDir, "profile.dynamic.json"));

        var runner = CreateRunner(new RebuildResultDto(lore, ["Normal ability"], ["Feat"], ["Trait"], ["Death Stare"]));
        var (replaced, message) = await runner.RunAsync();

        Assert.False(replaced);
        Assert.Contains("empty", message);
        Assert.Equal(originalLore, _content.LoadRawLoreMarkdown());
        Assert.Equal(originalDynamic, File.ReadAllText(Path.Combine(_tempDir, "profile.dynamic.json")));
    }
}
