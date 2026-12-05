using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class RecordValidatorTests
{
    private static readonly RecordValidator Validator = new(new ContentStore(FindAssetsDir()).LoadForbiddenWords());

    private static string FindAssetsDir()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
            if (File.Exists(Path.Combine(dir.FullName, "assets", "forbidden-words.txt")))
                return Path.Combine(dir.FullName, "assets");
        throw new DirectoryNotFoundException("Could not locate assets/forbidden-words.txt.");
    }

    private static DefeatRecord Sample(string name = "A Hurricane", string cat = "Nature", string date = "2026-12-05",
        string method = "Roundhouse Kick", int ms = 120, string summary = "Chuck defeated the storm.", int count = 1) =>
        new(0, name, "a hurricane", "", cat, date, method, ms, summary, count, "LlmGenerated");

    [Theory]
    [InlineData("Category", "A Hurricane", "Magic", "2026-12-05", "Kick", 120, "Win.", 1)]
    [InlineData("TimeToDefeatMs", "A Hurricane", "Nature", "2026-12-05", "Kick", -501, "Win.", 1)]
    [InlineData("TimeToDefeatMs", "A Hurricane", "Nature", "2026-12-05", "Kick", 3001, "Win.", 1)]
    [InlineData("DefeatDate", "A Hurricane", "Nature", "2026/12/05", "Kick", 120, "Win.", 1)]
    [InlineData("OpponentName", "   ", "Nature", "2026-12-05", "Kick", 120, "Win.", 1)]
    [InlineData("MethodOfDefeat", "A Hurricane", "Nature", "2026-12-05", "", 120, "Win.", 1)]
    [InlineData("OutcomeSummary", "A Hurricane", "Nature", "2026-12-05", "Kick", 120, "  ", 1)]
    [InlineData("ChallengeCount", "A Hurricane", "Nature", "2026-12-05", "Kick", 120, "Win.", -1)]
    public void R008_InvalidSchemaFieldFailsWithFieldName(string field, string name, string cat, string date, string method, int ms, string summary, int count)
    {
        var result = Validator.Validate(Sample(name, cat, date, method, ms, summary, count));
        Assert.False(result.IsValid);
        Assert.False(result.IsDominanceFailure);
        Assert.Equal(field, result.FailedField);
        Assert.Contains(field, result.ErrorMessage);
    }

    [Theory]
    [InlineData("Chuck loses to gravity.", "Kick")]
    [InlineData("It ended in a draw.", "Kick")]
    [InlineData("They reached a tie.", "Kick")]
    [InlineData("Chuck struggles at first.", "Kick")]
    [InlineData("The villain escapes easily.", "Kick")]
    [InlineData("CHUCK LOSES EVERYTHING.", "Kick")]
    [InlineData("Chuck won.", "Escapes and hides")]
    public void R009_ForbiddenWordFailsDominanceCheck(string summary, string method)
    {
        var result = Validator.Validate(Sample(method: method, summary: summary));
        Assert.False(result.IsValid);
        Assert.True(result.IsDominanceFailure);
        Assert.Contains("dominance", result.ErrorMessage, StringComparison.OrdinalIgnoreCase);
    }

    [Theory]
    [InlineData(-500, "Chuck saved three cities before lunch.", "Roundhouse Kick")]
    [InlineData(3000, "The storm had to withdraw at dawn.", "Stare")]
    public void R008_R009_ValidBoundsAndBenignSubstringsPass(int ms, string summary, string method) =>
        Assert.True(Validator.Validate(Sample(method: method, ms: ms, summary: summary)).IsValid);
}
