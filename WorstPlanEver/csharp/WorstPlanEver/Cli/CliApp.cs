using System.CommandLine;
using Google.GenAI;
using Microsoft.Extensions.AI;
using WorstPlanEver.Auditor;
using WorstPlanEver.Normalization;
using WorstPlanEver.Rendering;
using WorstPlanEver.Scanners;

namespace WorstPlanEver.Cli;

public static class CliApp
{
    private const string DefaultModel = "gemini-3.1-flash-lite";

    public static async Task<int> RunAsync(
        string[] args,
        TextWriter stdout,
        TextWriter stderr,
        ScannerOrchestrator? scannerOrchestrator = null,
        IChatClient? chatClient = null,
        Func<string, string?>? getEnvironmentVariable = null,
        CancellationToken cancellationToken = default)
    {
        ScannerOrchestrator orchestrator = scannerOrchestrator
            ?? new ScannerOrchestrator(new PathScannerLocator(), new ProcessRunner());

        var rootCommand = new RootCommand("Terraform static analysis and Jeff Albertson audit CLI")
        {
            CreateAnalyzeCommand(stdout, stderr, orchestrator, chatClient, getEnvironmentVariable)
        };

        ParseResult parsed = rootCommand.Parse(args);
        if (parsed.Errors.Count > 0)
        {
            // DC-03 reserves exit code 1 for severity breaches; CLI parse errors exit 2.
            foreach (var error in parsed.Errors)
            {
                stderr.WriteLine(error.Message);
            }

            return 2;
        }

        return await parsed.InvokeAsync(new InvocationConfiguration { Output = stdout, Error = stderr }, cancellationToken);
    }

    private static Command CreateAnalyzeCommand(
        TextWriter stdout,
        TextWriter stderr,
        ScannerOrchestrator orchestrator,
        IChatClient? chatClient,
        Func<string, string?>? getEnvironmentVariable)
    {
        var pathArg = new Argument<string>("path") { Description = "Target directory containing Terraform files", DefaultValueFactory = _ => "." };
        var modeOpt = new Option<string>("--mode") { Description = "Commentary mode: dev or ci", DefaultValueFactory = _ => "dev" };
        var formatOpt = new Option<string>("--format") { Description = "Output format: console, markdown, or xml", DefaultValueFactory = _ => "console" };
        var failOnOpt = new Option<string>("--fail-on") { Description = "Exit code 1 threshold: critical, high, medium, low, or none", DefaultValueFactory = _ => "high" };
        var dryRunOpt = new Option<bool>("--dry-run") { Description = "Output normalized findings without calling AI", DefaultValueFactory = _ => false };
        var modelOpt = new Option<string>("--model") { Description = "Gemini model ID", DefaultValueFactory = _ => DefaultModel };

        var command = new Command("analyze", "Analyze Terraform files in a directory")
        {
            pathArg, modeOpt, formatOpt, failOnOpt, dryRunOpt, modelOpt
        };

        command.SetAction(async (parseResult, ct) =>
        {
            if (!TryParseAnalyzeOptions(
                    parseResult.GetValue(pathArg) ?? ".",
                    parseResult.GetValue(modeOpt) ?? "dev",
                    parseResult.GetValue(formatOpt) ?? "console",
                    parseResult.GetValue(failOnOpt) ?? "high",
                    parseResult.GetValue(dryRunOpt),
                    parseResult.GetValue(modelOpt) ?? DefaultModel,
                    stderr,
                    out var options))
            {
                return 2;
            }

            return await ExecuteAnalyzeAsync(
                options!, stdout, stderr, orchestrator, chatClient, getEnvironmentVariable, ct);
        });

        return command;
    }

    private static async Task<int> ExecuteAnalyzeAsync(
        AnalyzeOptions options,
        TextWriter stdout,
        TextWriter stderr,
        ScannerOrchestrator orchestrator,
        IChatClient? chatClient,
        Func<string, string?>? getEnvironmentVariable,
        CancellationToken ct)
    {
        IReadOnlyList<RawScannerOutput> rawOutputs;
        try
        {
            rawOutputs = await orchestrator.RunAsync(options.TargetPath, stderr, ct);
        }
        catch (ScannerFatalException)
        {
            return 2;
        }

        IReadOnlyList<NormalizedFinding> findings;
        try
        {
            findings = SarifNormalizer.Normalize(rawOutputs, options.TargetPath);
        }
        catch (InvalidDataException ex)
        {
            stderr.WriteLine($"Error: {ex.Message}");
            return 2;
        }

        if (findings.Count == 0)
        {
            ReportRenderer.RenderZeroFindings(options.Format, stdout);
            return 0;
        }

        if (options.DryRun)
        {
            DryRunRenderer.Render(findings, options.Format, stdout);
            return ExitGate.Evaluate(findings, options.FailOn);
        }

        return await RunAuditAsync(options, findings, stdout, stderr, chatClient, getEnvironmentVariable, ct);
    }

    private static async Task<int> RunAuditAsync(
        AnalyzeOptions options,
        IReadOnlyList<NormalizedFinding> findings,
        TextWriter stdout,
        TextWriter stderr,
        IChatClient? chatClient,
        Func<string, string?>? getEnvironmentVariable,
        CancellationToken ct)
    {
        try
        {
            using IChatClient? ownedClient = chatClient is null
                ? CreateGeminiClient(options.Model, getEnvironmentVariable)
                : null;
            IChatClient activeClient = chatClient ?? ownedClient!;
            CappedFindings capped = FindingCapper.Cap(findings);
            AuditReport report = await new TerraformAuditor(activeClient).AuditAsync(capped, options.Mode, ct);

            ReportRenderer.RenderAudit(report, options.Format, stdout);
            return ExitGate.Evaluate(findings, options.FailOn);
        }
        catch (AuditFatalException ex)
        {
            stderr.WriteLine(ex.Message);
            return 2;
        }
    }

    private static IChatClient CreateGeminiClient(string modelId, Func<string, string?>? getEnvironmentVariable)
    {
        const string apiKeyEnvVar = "GEMINI_API_KEY";
        Func<string, string?> lookup = getEnvironmentVariable ?? GetEnvironmentVariableOrDotEnv;
        string? apiKey = lookup(apiKeyEnvVar);

        if (string.IsNullOrWhiteSpace(apiKey))
        {
            throw new AuditFatalException($"Error: {apiKeyEnvVar} environment variable is not set.");
        }

        return new Client(apiKey: apiKey).AsIChatClient(modelId);
    }

    private static string? GetEnvironmentVariableOrDotEnv(string name)
    {
        string? fromEnv = Environment.GetEnvironmentVariable(name);
        if (!string.IsNullOrWhiteSpace(fromEnv))
        {
            return fromEnv;
        }

        string dotEnvPath = Path.Combine(Directory.GetCurrentDirectory(), ".env");
        if (!File.Exists(dotEnvPath))
        {
            return null;
        }

        foreach (string rawLine in File.ReadLines(dotEnvPath))
        {
            string line = rawLine.Trim();
            if (line.Length == 0 || line.StartsWith('#'))
            {
                continue;
            }

            if (line.StartsWith("export ", StringComparison.Ordinal))
            {
                line = line[7..].TrimStart();
            }

            int eq = line.IndexOf('=');
            if (eq <= 0 || !string.Equals(line[..eq].Trim(), name, StringComparison.Ordinal))
            {
                continue;
            }

            string value = line[(eq + 1)..].Trim();
            if (value.Length >= 2 && ((value[0] == '"' && value[^1] == '"') || (value[0] == '\'' && value[^1] == '\'')))
            {
                value = value[1..^1];
            }

            return value;
        }

        return null;
    }

    private static bool TryParseAnalyzeOptions(
        string rawPath,
        string rawMode,
        string rawFormat,
        string rawFailOn,
        bool dryRun,
        string model,
        TextWriter stderr,
        out AnalyzeOptions? options)
    {
        options = null;

        if (!Directory.Exists(rawPath))
        {
            stderr.WriteLine($"Error: target path '{rawPath}' does not exist.");
            return false;
        }

        if (!TryParseOption(rawMode, "--mode", "dev, ci", stderr, out AudienceMode mode) ||
            !TryParseOption(rawFormat, "--format", "console, markdown, xml", stderr, out OutputFormat format) ||
            !TryParseOption(rawFailOn, "--fail-on", "critical, high, medium, low, none", stderr, out FailOnThreshold failOn))
        {
            return false;
        }

        options = new AnalyzeOptions(Path.GetFullPath(rawPath), mode, format, failOn, dryRun, model);
        return true;
    }

    private static bool TryParseOption<TEnum>(
        string rawValue,
        string optionName,
        string allowedValues,
        TextWriter stderr,
        out TEnum parsed) where TEnum : struct, Enum
    {
        if (Enum.TryParse(rawValue, ignoreCase: true, out parsed) && Enum.IsDefined(parsed))
        {
            return true;
        }

        stderr.WriteLine($"Error: unrecognized {optionName} '{rawValue}'. Expected: {allowedValues}.");
        return false;
    }
}
