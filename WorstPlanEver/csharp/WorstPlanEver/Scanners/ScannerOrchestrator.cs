namespace WorstPlanEver.Scanners;

public sealed class ScannerOrchestrator(IScannerLocator scannerLocator, IProcessRunner processRunner)
{
    private static readonly TimeSpan ScannerTimeout = TimeSpan.FromSeconds(60);

    private sealed record ScannerRunSpec(string Tool, ProcessCommand Command);
    private sealed record ScannerRunOutcome(string Tool, ProcessOutput? Output, bool TimedOut);

    public async Task<IReadOnlyList<RawScannerOutput>> RunAsync(
        string targetDir,
        TextWriter stderr,
        CancellationToken cancellationToken = default)
    {
        IReadOnlyList<ScannerRunSpec> specs = ResolveScanners(targetDir, stderr);

        if (!Directory.EnumerateFiles(targetDir, "*.tf", SearchOption.AllDirectories).Any())
        {
            return [];
        }

        using var timeoutCts = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        timeoutCts.CancelAfter(ScannerTimeout);

        ScannerRunOutcome[] outcomes = await Task.WhenAll(
            specs.Select(spec => ExecuteScannerAsync(spec, cancellationToken, timeoutCts.Token)));

        return ValidateOutcomes(outcomes, stderr);
    }

    private IReadOnlyList<ScannerRunSpec> ResolveScanners(string targetDir, TextWriter stderr)
    {
        string? tflintPath = scannerLocator.FindExecutable("tflint");
        string? trivyPath = scannerLocator.FindExecutable("trivy");

        if (tflintPath is null && trivyPath is null)
        {
            const string error = "Error: neither 'tflint' nor 'trivy' was found on PATH.";
            stderr.WriteLine(error);
            throw new ScannerFatalException(error);
        }

        var specs = new List<ScannerRunSpec>(2);
        if (tflintPath is not null)
        {
            specs.Add(new ScannerRunSpec("tflint", new ProcessCommand(tflintPath, ["--format=sarif"], targetDir)));
        }
        else
        {
            stderr.WriteLine("Warning: scanner 'tflint' not found on PATH; continuing with 'trivy'.");
        }

        if (trivyPath is not null)
        {
            specs.Add(new ScannerRunSpec("trivy", new ProcessCommand(trivyPath, ["config", "--format", "sarif", targetDir])));
        }
        else
        {
            stderr.WriteLine("Warning: scanner 'trivy' not found on PATH; continuing with 'tflint'.");
        }

        return specs;
    }

    private async Task<ScannerRunOutcome> ExecuteScannerAsync(
        ScannerRunSpec spec,
        CancellationToken callerToken,
        CancellationToken timeoutToken)
    {
        try
        {
            ProcessOutput output = await processRunner.RunAsync(spec.Command, timeoutToken);
            return new ScannerRunOutcome(spec.Tool, output, output.Canceled && !callerToken.IsCancellationRequested);
        }
        catch (OperationCanceledException) when (!callerToken.IsCancellationRequested)
        {
            return new ScannerRunOutcome(spec.Tool, null, TimedOut: true);
        }
    }

    private static IReadOnlyList<RawScannerOutput> ValidateOutcomes(ScannerRunOutcome[] outcomes, TextWriter stderr)
    {
        var results = new List<RawScannerOutput>(outcomes.Length);

        foreach (ScannerRunOutcome outcome in outcomes)
        {
            if (outcome.TimedOut)
            {
                string message = $"Error: scanner '{outcome.Tool}' timed out after 60 seconds.";
                stderr.WriteLine(message);
                throw new ScannerFatalException(message);
            }

            ProcessOutput output = outcome.Output!;
            if (!IsSuccessExitCode(outcome.Tool, output.ExitCode))
            {
                string detail = string.IsNullOrWhiteSpace(output.StandardError)
                    ? output.StandardOutput.Trim()
                    : output.StandardError.Trim();
                string message = $"Error: scanner '{outcome.Tool}' failed with exit code {output.ExitCode}: {detail}";
                stderr.WriteLine(message);
                throw new ScannerFatalException(message);
            }

            results.Add(new RawScannerOutput(outcome.Tool, output.StandardOutput));
        }

        return results;
    }

    private static bool IsSuccessExitCode(string tool, int exitCode) =>
        tool == "tflint" ? exitCode is 0 or 2 : exitCode == 0;
}
