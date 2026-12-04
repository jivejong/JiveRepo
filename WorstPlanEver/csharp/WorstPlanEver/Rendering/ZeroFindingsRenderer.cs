namespace WorstPlanEver.Rendering;

public static class ZeroFindingsRenderer
{
    public static void Render(OutputFormat format, TextWriter output)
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
}
