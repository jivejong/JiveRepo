using System.Xml;
using System.Xml.Linq;

namespace WorstPlanEver.Auditor;

public static class AuditXmlParser
{
    public static AuditReport Parse(string rawResponse)
    {
        if (string.IsNullOrWhiteSpace(rawResponse))
        {
            throw new AuditFatalException("Error: AI response was empty.");
        }

        string xmlText = StripMarkdownFences(rawResponse);
        XDocument document;
        try
        {
            document = XDocument.Parse(xmlText);
        }
        catch (XmlException ex)
        {
            throw new AuditFatalException($"Error: AI response is not valid XML: {ex.Message}", ex);
        }

        XElement? root = document.Root;
        if (root is null || root.Name.LocalName != "terraform_audit")
        {
            throw new AuditFatalException("Error: AI XML root element must be <terraform_audit>.");
        }

        string openingRoast = RequireNonEmptyText(root, "opening_roast", "<terraform_audit>");
        XElement findingsElement = root.Element("findings")
            ?? throw new AuditFatalException("Error: AI XML is missing <findings> element.");

        List<AuditFinding> findings = findingsElement.Elements("finding").Select(ParseFinding).ToList();
        (bool pass, string verdictText) = ParseVerdict(root);

        return new AuditReport(openingRoast, findings, pass, verdictText);
    }

    private static string StripMarkdownFences(string raw)
    {
        string text = raw.Trim();
        if (!text.StartsWith("```", StringComparison.Ordinal))
        {
            return text;
        }

        int newlineIndex = text.IndexOf('\n');
        text = newlineIndex >= 0 ? text[(newlineIndex + 1)..] : text[3..];
        text = text.TrimEnd();

        if (text.EndsWith("```", StringComparison.Ordinal))
        {
            text = text[..^3].TrimEnd();
        }

        return text.Trim();
    }

    private static AuditFinding ParseFinding(XElement element)
    {
        string ruleId = RequireAttribute(element, "rule_id", "<finding>");
        string filePath = RequireAttribute(element, "file", "<finding>");
        string rawLine = RequireAttribute(element, "line", "<finding>");

        if (!int.TryParse(rawLine, out int line) || line < 1)
        {
            throw new AuditFatalException($"Error: AI XML <finding> has invalid line '{rawLine}'.");
        }

        string roast = RequireNonEmptyText(element, "cbg_roast", "<finding>");
        string recommendedFix = RequireNonEmptyText(element, "recommended_fix", "<finding>");

        return new AuditFinding(ruleId, filePath, line, roast, recommendedFix);
    }

    private static (bool Pass, string Verdict) ParseVerdict(XElement root)
    {
        XElement verdictElement = root.Element("verdict")
            ?? throw new AuditFatalException("Error: AI XML is missing <verdict> element.");

        string rawPass = RequireAttribute(verdictElement, "pass", "<verdict>");
        if (!bool.TryParse(rawPass, out bool pass))
        {
            throw new AuditFatalException($"Error: AI XML <verdict pass=\"{rawPass}\"> must be 'true' or 'false'.");
        }

        string verdictText = verdictElement.Value.Trim();
        if (string.IsNullOrWhiteSpace(verdictText))
        {
            throw new AuditFatalException("Error: AI XML <verdict> must not be empty.");
        }

        return (pass, verdictText);
    }

    private static string RequireAttribute(XElement parent, string name, string parentLabel)
    {
        string? value = parent.Attribute(name)?.Value.Trim();
        if (string.IsNullOrWhiteSpace(value))
        {
            throw new AuditFatalException($"Error: AI XML {parentLabel} is missing attribute '{name}'.");
        }

        return value;
    }

    private static string RequireNonEmptyText(XElement parent, string elementName, string parentLabel)
    {
        XElement? child = parent.Element(elementName);
        if (child is null || string.IsNullOrWhiteSpace(child.Value))
        {
            throw new AuditFatalException($"Error: AI XML {parentLabel} is missing non-empty <{elementName}>.");
        }

        return child.Value.Trim();
    }
}
