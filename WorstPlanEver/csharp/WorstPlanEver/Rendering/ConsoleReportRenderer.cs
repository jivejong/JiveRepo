using Spectre.Console;
using WorstPlanEver.Auditor;

namespace WorstPlanEver.Rendering;

public static class ConsoleReportRenderer
{
    public static void Render(AuditReport report, TextWriter output)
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
}
