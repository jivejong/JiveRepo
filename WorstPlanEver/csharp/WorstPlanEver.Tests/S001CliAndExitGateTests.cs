using WorstPlanEver.Cli;
using Xunit;

namespace WorstPlanEver.Tests;

[Trait("Category", "S001")]
public sealed class S001CliAndExitGateTests
{
    [Fact]
    public async Task R001_MissingTargetPath_WritesPathToStderrAndExits2()
    {
        const string missingPath = "./nonexistent-s001-path";
        using var stdout = new StringWriter();
        using var stderr = new StringWriter();

        int exitCode = await CliApp.RunAsync(["analyze", missingPath], stdout, stderr);

        Assert.Equal(2, exitCode);
        Assert.Contains(missingPath, stderr.ToString());
    }

    [Theory]
    [InlineData(Severity.High, FailOnThreshold.High, 1)]
    [InlineData(Severity.Low, FailOnThreshold.High, 0)]
    [InlineData(Severity.Critical, FailOnThreshold.None, 0)]
    public void R011_ExitGate_EvaluatesSeverityAgainstThreshold(
        Severity severity, FailOnThreshold threshold, int expectedExitCode)
    {
        var finding = new NormalizedFinding(
            "tflint", "rule", severity, "main.tf", 1, 1, "msg", null, "1 | code");

        Assert.Equal(expectedExitCode, ExitGate.Evaluate([finding], threshold));
    }

    [Fact]
    public async Task R011_UnrecognizedFailOnValue_WritesErrorToStderrAndExits2()
    {
        using var stdout = new StringWriter();
        using var stderr = new StringWriter();

        int exitCode = await CliApp.RunAsync(["analyze", Path.GetTempPath(), "--fail-on", "bogus"], stdout, stderr);

        Assert.Equal(2, exitCode);
        Assert.Contains("bogus", stderr.ToString());
    }
}
