namespace ChuckNorrisVsTheWorld.Domain;

public sealed record FixedProfile(
    string Type,
    string Height,
    string Weight,
    string Origin,
    string Era,
    string Description,
    IReadOnlyDictionary<string, string> Attributes,
    string FirstSignatureMove,
    IReadOnlyList<string> Weaknesses);

public sealed record DynamicProfile(
    IReadOnlyList<string> Abilities,
    IReadOnlyList<string> NotableFeats,
    IReadOnlyList<string> NotableTraits,
    IReadOnlyList<string> OtherSignatureMoves);

public sealed record RebuildResultDto(
    string LoreMarkdown,
    IReadOnlyList<string> Abilities,
    IReadOnlyList<string> NotableFeats,
    IReadOnlyList<string> NotableTraits,
    IReadOnlyList<string> OtherSignatureMoves);

public sealed record FastestDefeat(string OpponentName, int TimeToDefeatMs, string DefeatDate);

public sealed record ProfileStats(int TotalDefeats, FastestDefeat? Fastest, string? MostFrequentMethod);
