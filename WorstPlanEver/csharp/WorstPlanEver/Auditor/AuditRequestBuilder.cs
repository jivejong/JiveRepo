using System.Xml.Linq;
using WorstPlanEver.Normalization;

namespace WorstPlanEver.Auditor;

public static class AuditRequestBuilder
{
    public static string BuildUserPrompt(CappedFindings cappedFindings, AudienceMode mode)
    {
        string modeValue = mode == AudienceMode.Ci ? "ci" : "dev";
        var root = new XElement(
            "audit_request",
            new XAttribute("mode", modeValue),
            new XAttribute("omitted_findings_count", cappedFindings.OmittedCount),
            cappedFindings.Findings.Select(BuildFindingElement));

        return new XDocument(root).ToString();
    }

    private static XElement BuildFindingElement(NormalizedFinding finding)
    {
        var element = new XElement(
            "finding",
            new XAttribute("source_tool", finding.SourceTool),
            new XAttribute("rule_id", finding.RuleId),
            new XAttribute("severity", finding.Severity.ToString().ToLowerInvariant()),
            new XAttribute("file", finding.FilePath),
            new XAttribute("start_line", finding.StartLine),
            new XAttribute("end_line", finding.EndLine),
            new XElement("message", finding.Message));

        if (!string.IsNullOrWhiteSpace(finding.HelpUri))
        {
            element.Add(new XElement("help_uri", finding.HelpUri));
        }

        element.Add(new XElement("code_snippet", finding.CodeSnippet));
        return element;
    }
}
