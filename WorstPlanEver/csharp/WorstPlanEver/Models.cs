namespace WorstPlanEver;

public enum Severity
{
    Low = 1,
    Medium = 2,
    High = 3,
    Critical = 4
}

public enum FailOnThreshold
{
    None = 0,
    Low = 1,
    Medium = 2,
    High = 3,
    Critical = 4
}

public enum AudienceMode
{
    Dev,
    Ci
}

public enum OutputFormat
{
    Console,
    Markdown,
    Xml
}

public sealed record NormalizedFinding(
    string SourceTool,
    string RuleId,
    Severity Severity,
    string FilePath,
    int StartLine,
    int EndLine,
    string Message,
    string? HelpUri,
    string CodeSnippet);

public sealed record AnalyzeOptions(
    string TargetPath,
    AudienceMode Mode,
    OutputFormat Format,
    FailOnThreshold FailOn,
    bool DryRun,
    string Model);
