using System.Collections.Concurrent;
using WorstPlanEver.Cli;
using WorstPlanEver.Scanners;
using Xunit;

namespace WorstPlanEver.Tests;

[Trait("Category", "S002")]
public sealed class S002ScannerOrchestratorTests
{
    [Fact]
    public async Task R002_BothScannersInstalled_RunsConcurrentlyAndCapturesOutputs()
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            var bothStarted = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
            int startedCount = 0;
            var commands = new ConcurrentBag<ProcessCommand>();

            var runner = new DelegateProcessRunner(async (cmd, _) =>
            {
                commands.Add(cmd);
                if (Interlocked.Increment(ref startedCount) == 2)
                {
                    bothStarted.TrySetResult();
                }

                await bothStarted.Task.WaitAsync(TimeSpan.FromSeconds(2));
                return cmd.FileName.Contains("tflint")
                    ? new ProcessOutput(2, "{\"tool\":\"tflint\"}", string.Empty)
                    : new ProcessOutput(0, "{\"tool\":\"trivy\"}", string.Empty);
            });

            var orchestrator = new ScannerOrchestrator(new MapScannerLocator(tflint: "/bin/tflint", trivy: "/bin/trivy"), runner);
            using var stderr = new StringWriter();

            IReadOnlyList<RawScannerOutput> outputs = await orchestrator.RunAsync(tempDir.FullName, stderr);

            Assert.Equal(string.Empty, stderr.ToString());
            Assert.Equal(2, outputs.Count);
            Assert.Contains(commands, c => c.FileName == "/bin/tflint" && c.WorkingDirectory == tempDir.FullName && c.Arguments.Contains("--format=sarif"));
            Assert.Contains(commands, c => c.FileName == "/bin/trivy" && c.Arguments.SequenceEqual(["config", "--format", "sarif", tempDir.FullName]));
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Fact]
    public async Task R002_DirectoryWithZeroTfFiles_SkipsScannersAndExits0()
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: false);
        try
        {
            int calls = 0;
            var runner = new DelegateProcessRunner((_, _) =>
            {
                Interlocked.Increment(ref calls);
                return Task.FromResult(new ProcessOutput(0, string.Empty, string.Empty));
            });

            var orchestrator = new ScannerOrchestrator(new MapScannerLocator("/bin/tflint", "/bin/trivy"), runner);
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(["analyze", tempDir.FullName], stdout, stderr, orchestrator);

            Assert.Equal(0, exitCode);
            Assert.Equal(0, calls);
            Assert.Contains("0 findings", stdout.ToString(), StringComparison.OrdinalIgnoreCase);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Theory]
    [InlineData("tflint", "trivy")]
    [InlineData("trivy", "tflint")]
    public async Task R003_OneScannerMissing_WarnsToStderrAndRunsAvailableScanner(string present, string missing)
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            var locator = new MapScannerLocator(
                tflint: present == "tflint" ? "/bin/tflint" : null,
                trivy: present == "trivy" ? "/bin/trivy" : null);
            var runner = new DelegateProcessRunner((_, _) => Task.FromResult(new ProcessOutput(0, "{}", string.Empty)));
            var orchestrator = new ScannerOrchestrator(locator, runner);
            using var stderr = new StringWriter();

            IReadOnlyList<RawScannerOutput> outputs = await orchestrator.RunAsync(tempDir.FullName, stderr);

            Assert.Single(outputs);
            Assert.Equal(present, outputs[0].SourceTool);
            Assert.Contains(missing, stderr.ToString());
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Fact]
    public async Task R003_ZeroScannersInstalled_WritesErrorToStderrAndExits2()
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            var orchestrator = new ScannerOrchestrator(
                new MapScannerLocator(null, null),
                new DelegateProcessRunner((_, _) => Task.FromResult(new ProcessOutput(0, string.Empty, string.Empty))));
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(["analyze", tempDir.FullName], stdout, stderr, orchestrator);

            Assert.Equal(2, exitCode);
            Assert.Contains("tflint", stderr.ToString());
            Assert.Contains("trivy", stderr.ToString());
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Theory]
    [InlineData("tflint", 1, false, "tflint fatal")]
    [InlineData("trivy", 1, false, "trivy fatal")]
    [InlineData("trivy", -1, true, "timed out")]
    public async Task R004_FatalExitCodeOrTimeout_WritesErrorToStderrAndExits2(
        string tool, int exitCode, bool canceled, string expectedStderr)
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            var locator = new MapScannerLocator(
                tflint: tool == "tflint" ? "/bin/tflint" : null,
                trivy: tool == "trivy" ? "/bin/trivy" : null);
            var runner = new DelegateProcessRunner((_, _) =>
                Task.FromResult(new ProcessOutput(exitCode, string.Empty, canceled ? string.Empty : expectedStderr, canceled)));
            var orchestrator = new ScannerOrchestrator(locator, runner);
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int result = await CliApp.RunAsync(["analyze", tempDir.FullName], stdout, stderr, orchestrator);

            Assert.Equal(2, result);
            Assert.Contains(expectedStderr, stderr.ToString(), StringComparison.OrdinalIgnoreCase);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    private static DirectoryInfo CreateTempTerraformDir(bool withTfFile)
    {
        DirectoryInfo dir = Directory.CreateTempSubdirectory("wpe-s002-");
        if (withTfFile)
        {
            File.WriteAllText(Path.Combine(dir.FullName, "main.tf"), "terraform {}\n");
        }

        return dir;
    }

    private sealed class MapScannerLocator(string? tflint, string? trivy) : IScannerLocator
    {
        public string? FindExecutable(string name) => name switch
        {
            "tflint" => tflint,
            "trivy" => trivy,
            _ => null
        };
    }

    private sealed class DelegateProcessRunner(Func<ProcessCommand, CancellationToken, Task<ProcessOutput>> handler) : IProcessRunner
    {
        public Task<ProcessOutput> RunAsync(ProcessCommand command, CancellationToken cancellationToken = default) =>
            handler(command, cancellationToken);
    }
}
