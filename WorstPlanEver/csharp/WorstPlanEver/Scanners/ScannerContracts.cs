namespace WorstPlanEver.Scanners;

public sealed record ProcessCommand(string FileName, IReadOnlyList<string> Arguments, string? WorkingDirectory = null);

public sealed record ProcessOutput(int ExitCode, string StandardOutput, string StandardError, bool Canceled = false);

public sealed record RawScannerOutput(string SourceTool, string SarifJson);

public sealed class ScannerFatalException(string message) : Exception(message);

public interface IScannerLocator
{
    string? FindExecutable(string name);
}

public interface IProcessRunner
{
    Task<ProcessOutput> RunAsync(ProcessCommand command, CancellationToken cancellationToken = default);
}
