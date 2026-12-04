namespace WorstPlanEver.Auditor;

public sealed record AuditFinding(
    string RuleId,
    string FilePath,
    int Line,
    string Roast,
    string RecommendedFix);

public sealed record AuditReport(
    string OpeningRoast,
    IReadOnlyList<AuditFinding> Findings,
    bool Pass,
    string Verdict);

public sealed class AuditFatalException(string message, Exception? innerException = null)
    : Exception(message, innerException);
