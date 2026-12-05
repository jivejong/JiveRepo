namespace ChuckNorrisVsTheWorld.Domain;

public sealed record SubmissionInput(string Name, string? Description = null);

public sealed record OutcomeViewModel(
    string OpponentName,
    string Category,
    string DefeatDate,
    string MethodOfDefeat,
    int TimeToDefeatMs,
    string OutcomeSummary,
    int ChallengeCount)
{
    public static OutcomeViewModel FromRecord(DefeatRecord record, int challengeCount) => new(
        record.OpponentName,
        record.Category,
        record.DefeatDate,
        record.MethodOfDefeat,
        record.TimeToDefeatMs,
        record.OutcomeSummary,
        challengeCount);
}

public sealed record GeneratedDefeatDto(
    string OpponentDescription,
    string Category,
    string MethodOfDefeat,
    int TimeToDefeatMs,
    string OutcomeSummary);

public sealed record JokeEnrichmentDto(
    string OpponentDescription,
    string Category,
    string MethodOfDefeat,
    int TimeToDefeatMs);

public sealed record SubmissionResult(
    OutcomeViewModel? Outcome = null,
    string? ErrorMessage = null);
