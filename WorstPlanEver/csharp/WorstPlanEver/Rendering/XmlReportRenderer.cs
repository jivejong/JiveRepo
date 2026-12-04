using System.Xml.Linq;
using WorstPlanEver.Auditor;

namespace WorstPlanEver.Rendering;

public static class XmlReportRenderer
{
    public static void Render(AuditReport report, TextWriter output)
    {
        var root = new XElement(
            "terraform_audit",
            new XElement("opening_roast", report.OpeningRoast),
            new XElement(
                "findings",
                report.Findings.Select(f => new XElement(
                    "finding",
                    new XAttribute("rule_id", f.RuleId),
                    new XAttribute("file", f.FilePath),
                    new XAttribute("line", f.Line),
                    new XElement("cbg_roast", f.Roast),
                    new XElement("recommended_fix", f.RecommendedFix)))),
            new XElement(
                "verdict",
                new XAttribute("pass", report.Pass ? "true" : "false"),
                report.Verdict));

        output.WriteLine(new XDocument(root).ToString());
    }
}
