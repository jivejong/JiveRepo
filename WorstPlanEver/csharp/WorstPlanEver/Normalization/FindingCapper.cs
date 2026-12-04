namespace WorstPlanEver.Normalization;

public sealed record CappedFindings(IReadOnlyList<NormalizedFinding> Findings, int OmittedCount);

public static class FindingCapper
{
    public static CappedFindings Cap(IReadOnlyList<NormalizedFinding> findings, int max = 25)
    {
        List<NormalizedFinding> sorted = findings
            .OrderByDescending(f => f.Severity)
            .ThenBy(f => f.FilePath, StringComparer.Ordinal)
            .ThenBy(f => f.StartLine)
            .ThenBy(f => f.RuleId, StringComparer.Ordinal)
            .ToList();

        if (sorted.Count <= max)
        {
            return new CappedFindings(sorted, 0);
        }

        return new CappedFindings(sorted.Take(max).ToList(), sorted.Count - max);
    }
}
