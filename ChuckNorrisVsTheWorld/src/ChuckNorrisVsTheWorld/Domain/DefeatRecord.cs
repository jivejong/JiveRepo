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

    public static string FormatEmbeddingText(string name, string? description) =>
        string.IsNullOrWhiteSpace(description) ? name.Trim() : $"{name.Trim()}: {description.Trim()}";
}

public sealed record CategoryCount(string Category, int Count);
public sealed record YearCount(int Year, int Count);
public sealed record BucketCount(string Label, int Count);
