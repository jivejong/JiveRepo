using System.Diagnostics;

namespace WorstPlanEver.Scanners;

public sealed class ProcessRunner : IProcessRunner
{
    public async Task<ProcessOutput> RunAsync(ProcessCommand command, CancellationToken cancellationToken = default)
    {
        var startInfo = new ProcessStartInfo(command.FileName)
        {
            // Process.RunAndCaptureTextAsync throws InvalidOperationException unless both streams are redirected.
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true
        };

        if (!string.IsNullOrWhiteSpace(command.WorkingDirectory))
        {
            startInfo.WorkingDirectory = command.WorkingDirectory;
        }

        foreach (string arg in command.Arguments)
        {
            startInfo.ArgumentList.Add(arg);
        }

        ProcessTextOutput result = await Process.RunAndCaptureTextAsync(startInfo, cancellationToken);
        return new ProcessOutput(
            result.ExitStatus.ExitCode,
            result.StandardOutput,
            result.StandardError,
            result.ExitStatus.Canceled);
    }
}
