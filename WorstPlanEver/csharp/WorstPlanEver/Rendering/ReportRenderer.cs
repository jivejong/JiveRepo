using System.Xml.Linq;
using Spectre.Console;
using WorstPlanEver.Auditor;

namespace WorstPlanEver.Rendering;

public interface IReportRenderer
{
    void RenderAudit(AuditReport report, OutputFormat format, TextWriter output);
    void RenderZeroFindings(OutputFormat format, TextWriter output);
}

public sealed class ReportRenderer : IReportRenderer
{
    public void RenderAudit(AuditReport report, OutputFormat format, TextWriter output)
    {
        switch (format)
        {
            case OutputFormat.Markdown:
                RenderMarkdown(report, output);
                break;
            case OutputFormat.Xml:
                RenderXml(report, output);
                break;
            default:
                RenderConsole(report, output);
                break;
        }
    }

    public void RenderZeroFindings(OutputFormat format, TextWriter output)
    {
        string text = format switch
        {
            OutputFormat.Xml =>
                "<terraform_audit><opening_roast>Worst. Scan. Ever... because there is nothing to complain about.</opening_roast><findings /><verdict pass=\"true\">Zero findings detected.</verdict></terraform_audit>",
            OutputFormat.Markdown =>
                "## WorstPlanEver Audit\n\nZero findings detected. Pass.",
            _ =>
                "WorstPlanEver: 0 findings detected. Pass."
        };

        output.WriteLine(text);
    }

    private static void RenderConsole(AuditReport report, TextWriter output)
    {
        IAnsiConsole console = AnsiConsole.Create(new AnsiConsoleSettings
        {
            Out = new AnsiConsoleOutput(output),
            Interactive = InteractionSupport.No
        });

        console.Write(new Panel(Markup.Escape(report.OpeningRoast))
        {
            Header = new PanelHeader("WorstPlanEver Audit")
        });

        foreach (AuditFinding finding in report.Findings)
        {
            console.WriteLine();
            console.MarkupLine($"[bold yellow]{Markup.Escape(finding.RuleId)}[/] ({Markup.Escape(finding.FilePath)}:{finding.Line})");
            console.MarkupLine(Markup.Escape(finding.Roast));
            console.Write(new Panel(Markup.Escape(finding.RecommendedFix))
            {
                Header = new PanelHeader("Recommended HCL Fix")
            });
        }

        string badge = report.Pass ? "[bold green]PASS[/]" : "[bold red]FAIL[/]";
        string header = report.Pass ? "Verdict: PASS" : "Verdict: FAIL";
        console.WriteLine();
        console.Write(new Panel($"{badge} {Markup.Escape(report.Verdict)}")
        {
            Header = new PanelHeader(header)
        });
    }

    private static void RenderMarkdown(AuditReport report, TextWriter output)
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

    private static void RenderXml(AuditReport report, TextWriter output)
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
