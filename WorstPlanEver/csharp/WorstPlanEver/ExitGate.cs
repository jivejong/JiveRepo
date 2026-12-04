namespace WorstPlanEver;

public static class ExitGate
{
    public static int Evaluate(IReadOnlyList<NormalizedFinding> findings, FailOnThreshold threshold)
    {
        if (threshold == FailOnThreshold.None || findings.Count == 0)
        {
            return 0;
        }

        return findings.Any(f => (int)f.Severity >= (int)threshold) ? 1 : 0;
    }
}
