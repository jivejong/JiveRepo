using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using Microsoft.Data.Sqlite;
using Xunit;

namespace ChuckNorrisVsTheWorld.Tests;

public sealed class ProfileTests : IDisposable
{
    private readonly string _dbPath = Path.Combine(Path.GetTempPath(), $"cnvtw_{Guid.NewGuid():N}.db");
    private readonly DefeatStore _store;

    public ProfileTests() => _store = new DefeatStore($"Data Source={_dbPath}");

    public void Dispose()
    {
        SqliteConnection.ClearPool(new SqliteConnection($"Data Source={_dbPath}"));
        if (File.Exists(_dbPath)) File.Delete(_dbPath);
    }

    private static DefeatRecord Row(string name, string date, string method, int ms) =>
        new(0, name, DefeatRecord.NormalizeName(name), "desc", "Nature", date, method, ms, "Chuck won.", 0, "CanonicalSeed");

    [Fact]
    public async Task R012_R013_R014_GetProfileStatsReturnsTotalsFastestAndMostFrequentWithTieBreakers()
    {
        await _store.InitializeAsync();

        await _store.InsertBatchAsync([
            Row("Late Flash", "2020-01-01", "Roundhouse Kick", -500),
            Row("Early Flash", "1985-11-05", "Death Stare", -500),
            Row("Hurricane", "2005-08-29", "Roundhouse Kick", 120),
            Row("Slow Titan", "2024-05-01", "Death Stare", 3000)
        ]);

        var tied = await _store.GetProfileStatsAsync();
        Assert.Equal(4, tied.TotalDefeats);
        Assert.Equal("Early Flash", tied.Fastest?.OpponentName);
        Assert.Equal(-500, tied.Fastest?.TimeToDefeatMs);
        Assert.Equal("Death Stare", tied.MostFrequentMethod);

        await _store.InsertAsync(Row("Extra Storm", "2025-01-01", "Roundhouse Kick", 50), [1f, 0f]);
        var updated = await _store.GetProfileStatsAsync();
        Assert.Equal(5, updated.TotalDefeats);
        Assert.Equal("Roundhouse Kick", updated.MostFrequentMethod);
    }

    [Fact]
    public async Task R034_EmptyDatasetProfileStatsHaveZeroTotalAndNoFastestOrMethod()
    {
        await _store.InitializeAsync();

        var empty = await _store.GetProfileStatsAsync();

        Assert.Equal(0, empty.TotalDefeats);
        Assert.Null(empty.Fastest);
        Assert.Null(empty.MostFrequentMethod);
    }

    [Fact]
    public void R015_R016_R017_R018_R019_ProfileAssetsEnforceFixedInvariantsAndStartingSet()
    {
        var content = new ContentStore(Path.GetFullPath(Path.Combine(AppContext.BaseDirectory, "..", "..", "..", "..", "..", "assets")));
        var fixedProfile = content.LoadFixedProfile();
        var dynamicProfile = content.LoadDynamicProfile();

        Assert.Equal("Legendary", fixedProfile.Type);
        Assert.Equal("6'1\" (variable)", fixedProfile.Height);
        Assert.Equal("200 lbs (or more)", fixedProfile.Weight);
        Assert.Equal("Texas, USA", fixedProfile.Origin);
        Assert.Equal("Since 1940", fixedProfile.Era);
        Assert.False(string.IsNullOrWhiteSpace(fixedProfile.Description));
        Assert.NotEmpty(fixedProfile.Attributes);
        Assert.All(fixedProfile.Attributes.Values, v => Assert.Equal("∞", v));
        Assert.Equal("Roundhouse Kick", fixedProfile.FirstSignatureMove);
        Assert.Equal(["None"], fixedProfile.Weaknesses);

        Assert.NotEmpty(dynamicProfile.Abilities);
        Assert.NotEmpty(dynamicProfile.NotableFeats);
        Assert.NotEmpty(dynamicProfile.NotableTraits);
        Assert.NotEmpty(dynamicProfile.OtherSignatureMoves);
    }
}
