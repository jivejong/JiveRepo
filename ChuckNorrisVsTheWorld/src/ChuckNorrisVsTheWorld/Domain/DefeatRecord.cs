using System.Text.RegularExpressions;

namespace ChuckNorrisVsTheWorld.Domain;

public sealed record DefeatRecord(
    int Id,
    string OpponentName,
    string NormalizedName,
    string OpponentDescription,
    string Category,
    string DefeatDate,
    string MethodOfDefeat,
    int TimeToDefeatMs,
    string OutcomeSummary,
    int ChallengeCount,
    string Source)
{
    public static readonly string[] Categories =
    [
        "Nature",
        "Physics",
        "Pop Culture",
        "History",
        "Technology",
        "Mythology",
        "Everyday"
    ];

    public static string NormalizeName(string name) =>
        Regex.Replace(name.Trim(), @"\s+", " ").ToLowerInvariant();
}

public sealed record CategoryCount(string Category, int Count);
