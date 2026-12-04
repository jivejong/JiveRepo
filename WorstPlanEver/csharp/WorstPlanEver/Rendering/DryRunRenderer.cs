using System.Xml.Linq;
using Spectre.Console;

namespace WorstPlanEver.Rendering;

public interface IDryRunRenderer
{
    void Render(IReadOnlyList<NormalizedFinding> findings, OutputFormat format, TextWriter output);
}

public sealed class DryRunRenderer : IDryRunRenderer
{
    public void Render(IReadOnlyList<NormalizedFinding> findings, OutputFormat format, TextWriter output)
    {
        switch (format)
        {
            case OutputFormat.Markdown:
                RenderMarkdown(findings, output);
                break;
            case OutputFormat.Xml:
                RenderXml(findings, output);
                break;
            default:
                RenderConsole(findings, output);
                break;
        }
    }

    private static void RenderConsole(IReadOnlyList<NormalizedFinding> findings, TextWriter output)
    {
        IAnsiConsole console = AnsiConsole.Create(new AnsiConsoleSettings
        {
            Out = new AnsiConsoleOutput(output),
            Interactive = InteractionSupport.No
        });

        var table = new Table()
            .AddColumn("Severity")
            .AddColumn("Tool")
            .AddColumn("Rule")
            .AddColumn("Location")
            .AddColumn("Message");

        foreach (NormalizedFinding finding in findings)
        {
            table.AddRow(
                Markup.Escape(finding.Severity.ToString()),
                Markup.Escape(finding.SourceTool),
                Markup.Escape(finding.RuleId),
                Markup.Escape($"{finding.FilePath}:{finding.StartLine}"),
                Markup.Escape(finding.Message));
        }

        console.Write(table);

        foreach (NormalizedFinding finding in findings.Where(f => !string.IsNullOrWhiteSpace(f.CodeSnippet)))
        {
            console.WriteLine();
            console.MarkupLine($"[bold]{Markup.Escape(finding.RuleId)}[/] ({Markup.Escape(finding.FilePath)}:{finding.StartLine})");
            console.WriteLine(finding.CodeSnippet);
        }
    }

    private static void RenderMarkdown(IReadOnlyList<NormalizedFinding> findings, TextWriter output)
    {
        output.WriteLine($"## WorstPlanEver Dry-Run Findings ({findings.Count})");

        foreach (NormalizedFinding finding in findings)
        {
            output.WriteLine();
            output.WriteLine($"### [{finding.Severity}] {finding.RuleId} ({finding.SourceTool})");
            output.WriteLine($"- **Location:** `{finding.FilePath}:{finding.StartLine}`");
            output.WriteLine($"- **Message:** {finding.Message}");
            if (!string.IsNullOrWhiteSpace(finding.HelpUri))
            {
                output.WriteLine($"- **Reference:** {finding.HelpUri}");
            }

            if (!string.IsNullOrWhiteSpace(finding.CodeSnippet))
            {
                output.WriteLine();
                output.WriteLine("```hcl");
                output.WriteLine(finding.CodeSnippet);
                output.WriteLine("```");
            }
        }
    }

    private static void RenderXml(IReadOnlyList<NormalizedFinding> findings, TextWriter output)
    {
        var root = new XElement(
            "findings",
            findings.Select(f =>
            {
                var element = new XElement(
                    "finding",
                    new XAttribute("source_tool", f.SourceTool),
                    new XAttribute("rule_id", f.RuleId),
                    new XAttribute("severity", f.Severity.ToString().ToLowerInvariant()),
                    new XAttribute("file", f.FilePath),
                    new XAttribute("start_line", f.StartLine),
                    new XAttribute("end_line", f.EndLine),
                    new XElement("message", f.Message));

                if (!string.IsNullOrWhiteSpace(f.HelpUri))
                {
                    element.Add(new XElement("help_uri", f.HelpUri));
                }

                element.Add(new XElement("code_snippet", f.CodeSnippet));
                return element;
            }));

        output.WriteLine(new XDocument(root).ToString());
    }
}
