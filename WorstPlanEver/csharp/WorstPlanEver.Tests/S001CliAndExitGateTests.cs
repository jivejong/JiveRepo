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

    [Fact]
    public async Task R009_ZeroFindings_WritesPassMessageAndExits0()
    {
        using var stdout = new StringWriter();
        using var stderr = new StringWriter();

        int exitCode = await CliApp.RunAsync(["analyze", Path.GetTempPath()], stdout, stderr);

        Assert.Equal(0, exitCode);
        Assert.Equal(string.Empty, stderr.ToString());
        Assert.Contains("0 findings", stdout.ToString(), StringComparison.OrdinalIgnoreCase);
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

    [Theory]
    [InlineData("--fail-on", "bogus")]
    [InlineData("--mode", "bogus")]
    [InlineData("--format", "bogus")]
    public async Task R011_R012_R013_UnrecognizedOptionValue_WritesErrorToStderrAndExits2(
        string option, string value)
    {
        using var stdout = new StringWriter();
        using var stderr = new StringWriter();

        int exitCode = await CliApp.RunAsync(["analyze", Path.GetTempPath(), option, value], stdout, stderr);

        Assert.Equal(2, exitCode);
        Assert.Contains(value, stderr.ToString());
    }
}
