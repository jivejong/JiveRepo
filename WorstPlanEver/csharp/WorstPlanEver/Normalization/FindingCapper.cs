namespace WorstPlanEver.Normalization;

public sealed record CappedFindings(IReadOnlyList<NormalizedFinding> Findings, int OmittedCount);

public static class FindingCapper
{
    private const int MaxFindings = 25;

    public static CappedFindings Cap(IReadOnlyList<NormalizedFinding> findings)
    {
        List<NormalizedFinding> sorted = findings
            .OrderByDescending(f => f.Severity)
            .ThenBy(f => f.FilePath, StringComparer.Ordinal)
            .ThenBy(f => f.StartLine)
            .ThenBy(f => f.RuleId, StringComparer.Ordinal)
            .ToList();

        if (sorted.Count <= MaxFindings)
        {
            return new CappedFindings(sorted, 0);
        }

        return new CappedFindings(sorted.Take(MaxFindings).ToList(), sorted.Count - MaxFindings);
    }
}
