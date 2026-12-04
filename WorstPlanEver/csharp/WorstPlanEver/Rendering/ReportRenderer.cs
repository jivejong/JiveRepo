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
                MarkdownReportRenderer.Render(report, output);
                break;
            case OutputFormat.Xml:
                XmlReportRenderer.Render(report, output);
                break;
            default:
                ConsoleReportRenderer.Render(report, output);
                break;
        }
    }

    public void RenderZeroFindings(OutputFormat format, TextWriter output) =>
        ZeroFindingsRenderer.Render(format, output);
}
