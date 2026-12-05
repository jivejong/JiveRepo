using System.Globalization;
using System.Text.RegularExpressions;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class RecordValidator : IRecordValidator
{
    private readonly Regex? _forbiddenRegex;

    public RecordValidator(IReadOnlyList<string> forbiddenWords)
    {
        var patterns = forbiddenWords
            .Where(w => !string.IsNullOrWhiteSpace(w))
            .Select(w => Regex.Escape(w.Trim()))
            .OrderByDescending(p => p.Length)
            .ToArray();

        _forbiddenRegex = patterns.Length > 0
            ? new Regex($@"\b(?:{string.Join('|', patterns)})\b", RegexOptions.IgnoreCase | RegexOptions.Compiled)
            : null;
    }

    public ValidationResult Validate(DefeatRecord candidate)
    {
        if (string.IsNullOrWhiteSpace(candidate.OpponentName))
            return SchemaFail(nameof(candidate.OpponentName), "OpponentName is required.");
        if (!DefeatRecord.Categories.Contains(candidate.Category, StringComparer.Ordinal))
            return SchemaFail(nameof(candidate.Category), $"Category '{candidate.Category}' is not one of the 7 allowed values.");
        if (!DateOnly.TryParseExact(candidate.DefeatDate, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out _))
            return SchemaFail(nameof(candidate.DefeatDate), "DefeatDate must use yyyy-MM-dd format.");
        if (string.IsNullOrWhiteSpace(candidate.MethodOfDefeat))
            return SchemaFail(nameof(candidate.MethodOfDefeat), "MethodOfDefeat cannot be empty.");
        if (candidate.TimeToDefeatMs is < -500 or > 3000)
            return SchemaFail(nameof(candidate.TimeToDefeatMs), "TimeToDefeatMs must be between -500 and 3000.");
        if (string.IsNullOrWhiteSpace(candidate.OutcomeSummary))
            return SchemaFail(nameof(candidate.OutcomeSummary), "OutcomeSummary cannot be empty.");
        if (candidate.ChallengeCount < 0)
            return SchemaFail(nameof(candidate.ChallengeCount), "ChallengeCount cannot be negative.");

        var summaryCheck = CheckDominance(nameof(candidate.OutcomeSummary), candidate.OutcomeSummary);
        if (!summaryCheck.IsValid) return summaryCheck;

        return CheckDominance(nameof(candidate.MethodOfDefeat), candidate.MethodOfDefeat);
    }

    public ValidationResult CheckDominance(string field, string text)
    {
        if (_forbiddenRegex is null || string.IsNullOrWhiteSpace(text)) return new ValidationResult(true);
        var match = _forbiddenRegex.Match(text);
        return match.Success
            ? new ValidationResult(false, field, $"Dominance check failed: {field} contains forbidden word '{match.Value}'.", IsDominanceFailure: true)
            : new ValidationResult(true);
    }

    private static ValidationResult SchemaFail(string field, string message) =>
        new(false, field, $"{field}: {message}");
}
