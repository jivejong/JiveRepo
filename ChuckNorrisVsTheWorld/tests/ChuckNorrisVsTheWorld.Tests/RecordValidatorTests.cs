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

    private static DefeatRecord Sample(string cat = "Nature", string method = "Roundhouse Kick", int ms = 120,
        string summary = "Chuck defeated the storm.") =>
        new(0, "A Hurricane", "a hurricane", "", cat, "2026-12-05", method, ms, summary, 1, "LlmGenerated");

    [Theory]
    [InlineData("Category", "Magic", "Kick", 120, "Win.")]
    [InlineData("TimeToDefeatMs", "Nature", "Kick", -501, "Win.")]
    [InlineData("TimeToDefeatMs", "Nature", "Kick", 3001, "Win.")]
    [InlineData("MethodOfDefeat", "Nature", "", 120, "Win.")]
    [InlineData("OutcomeSummary", "Nature", "Kick", 120, "  ")]
    public void R008_InvalidSchemaFieldFailsWithFieldName(string field, string cat, string method, int ms, string summary)
    {
        var result = Validator.Validate(Sample(cat, method, ms, summary));
        Assert.False(result.IsValid);
        Assert.DoesNotContain("Dominance check failed", result.ErrorMessage);
        Assert.StartsWith($"{field}:", result.ErrorMessage);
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
        Assert.Contains("Dominance check failed", result.ErrorMessage);
    }

    [Theory]
    [InlineData(-500, "Chuck saved three cities before lunch.", "Roundhouse Kick")]
    [InlineData(3000, "The storm had to withdraw at dawn.", "Stare")]
    public void R008_R009_ValidBoundsAndBenignSubstringsPass(int ms, string summary, string method) =>
        Assert.True(Validator.Validate(Sample(method: method, ms: ms, summary: summary)).IsValid);
}
