using WorstPlanEver.Auditor;

namespace WorstPlanEver.Rendering;

public static class MarkdownReportRenderer
{
    public static void Render(AuditReport report, TextWriter output)
    {
        string status = report.Pass ? "PASS" : "FAIL";
        output.WriteLine($"## WorstPlanEver Infrastructure Audit ({status})");
        output.WriteLine();
        output.WriteLine(report.OpeningRoast);

        foreach (AuditFinding finding in report.Findings)
        {
            output.WriteLine();
            output.WriteLine($"### `{finding.RuleId}` (`{finding.FilePath}:{finding.Line}`)");
            output.WriteLine(finding.Roast);
            output.WriteLine();
            output.WriteLine("```hcl");
            output.WriteLine(finding.RecommendedFix);
            output.WriteLine("```");
        }

        output.WriteLine();
        output.WriteLine("### Verdict");
        output.WriteLine(report.Verdict);
    }
}
