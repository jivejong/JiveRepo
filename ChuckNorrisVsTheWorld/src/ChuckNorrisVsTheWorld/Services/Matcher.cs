using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class Matcher(IDefeatStore store)
{
    public Task<DefeatRecord?> MatchAsync(string opponentName) =>
        store.FindByNormalizedNameAsync(DefeatRecord.NormalizeName(opponentName));
}
