using System.Text.RegularExpressions;
using ChuckNorrisVsTheWorld.Data;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class LoreTests
{
    [Theory]
    [InlineData("He does not sleep; he waits \\[F17\\].\nNext line.", "He does not sleep; he waits.\nNext line.")]
    [InlineData("Born in 1940 \\[R2\\] and coded \\[J1\\]!", "Born in 1940 and coded!")]
    [InlineData("Plays violin \\[F45a\\] and holds air \\[F4, F90, R4\\].", "Plays violin and holds air.")]
    [InlineData("Unescaped [F17] tag here.", "Unescaped tag here.")]
    public void R020_StripReferenceTagsRemovesAllTagFormsAndPreservesLineBreaks(string input, string expected)
    {
        Assert.Equal(expected, ContentStore.StripReferenceTags(input));
    }

    [Fact]
    public async Task R020_GetDisplayLoreAsyncReturnsRepoLoreWithoutReferenceTags()
    {
        var content = new ContentStore(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));

        string lore = await content.GetDisplayLoreAsync();

        Assert.Contains("The Lore of Chuck Norris", lore);
        Assert.Contains("The dinosaurs gave him a bad look, with well-known results.", lore);
        Assert.DoesNotMatch(new Regex(@"\\?\[\s*[FRJ]\d+[a-z]?(?:\s*,\s*[FRJ]\d+[a-z]?)*\s*\\?\]"), lore);
    }
}
