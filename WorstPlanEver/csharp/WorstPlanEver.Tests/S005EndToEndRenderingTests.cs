using System.Xml.Linq;
using Microsoft.Extensions.AI;
using WorstPlanEver.Cli;
using WorstPlanEver.Scanners;
using Xunit;

namespace WorstPlanEver.Tests;

[Trait("Category", "S005")]
public sealed class S005EndToEndRenderingTests
{
    [Theory]
    [InlineData("console", "dev", "high", 1)]
    [InlineData("markdown", "ci", "high", 1)]
    [InlineData("xml", "ci", "critical", 0)]
    public async Task R008_R011_R012_R013_EndToEndAnalyze_RendersAllFormatsAndAppliesExitGate(
        string format,
        string mode,
        string failOn,
        int expectedExit)
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            const string aiXml = """
                <terraform_audit>
                  <opening_roast>Worst. Storage. Ever.</opening_roast>
                  <findings>
                    <finding rule_id="AVD-AWS-0086" file="main.tf" line="1">
                      <cbg_roast>Public bucket exposure at main.tf:1.</cbg_roast>
                      <recommended_fix><![CDATA[acl = "private"]]></recommended_fix>
                    </finding>
                  </findings>
                  <verdict pass="false">Rejected until S3 bucket is private.</verdict>
                </terraform_audit>
                """;

            var chatClient = new FakeChatClient(aiXml);
            var orchestrator = CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(
                ["analyze", tempDir.FullName, "--format", format, "--mode", mode, "--fail-on", failOn],
                stdout,
                stderr,
                orchestrator,
                chatClient: chatClient);

            string output = stdout.ToString();
            Assert.Equal(expectedExit, exitCode);
            Assert.Equal(string.Empty, stderr.ToString());
            Assert.Equal(mode, XDocument.Parse(chatClient.LastUserPrompt).Root!.Attribute("mode")?.Value);

            if (format == "xml")
            {
                XDocument doc = XDocument.Parse(output);
                Assert.Equal("terraform_audit", doc.Root?.Name.LocalName);
                Assert.Equal("AVD-AWS-0086", doc.Root!.Element("findings")?.Element("finding")?.Attribute("rule_id")?.Value);
                Assert.Equal("false", doc.Root!.Element("verdict")?.Attribute("pass")?.Value);
            }
            else if (format == "markdown")
            {
                Assert.Contains("## WorstPlanEver Infrastructure Audit (FAIL)", output);
                Assert.Contains("```hcl", output);
                Assert.Contains("### Verdict", output);
            }
            else
            {
                Assert.Contains("AVD-AWS-0086", output);
                Assert.Contains("acl = \"private\"", output);
                Assert.Contains("FAIL", output);
            }
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Theory]
    [InlineData("console")]
    [InlineData("markdown")]
    [InlineData("xml")]
    public async Task R009_R013_ZeroFindings_RendersValidOutputAcrossAllFormats(string format)
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: false);
        try
        {
            var chatClient = new FakeChatClient("<unused />");
            var orchestrator = CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(
                ["analyze", tempDir.FullName, "--format", format],
                stdout,
                stderr,
                orchestrator,
                chatClient: chatClient);

            string output = stdout.ToString();
            Assert.Equal(0, exitCode);
            Assert.Equal(string.Empty, stderr.ToString());
            Assert.Equal(0, chatClient.Calls);

            if (format == "xml")
            {
                XDocument doc = XDocument.Parse(output);
                Assert.Equal("terraform_audit", doc.Root?.Name.LocalName);
                Assert.Equal("true", doc.Root!.Element("verdict")?.Attribute("pass")?.Value);
            }
            else
            {
                Assert.Contains("Pass.", output, StringComparison.OrdinalIgnoreCase);
            }
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    private static DirectoryInfo CreateTempTerraformDir(bool withTfFile)
    {
        DirectoryInfo dir = Directory.CreateTempSubdirectory("wpe-s005-");
        if (withTfFile)
        {
            File.WriteAllText(Path.Combine(dir.FullName, "main.tf"), "resource \"aws_s3_bucket\" \"b\" {}\n");
        }

        return dir;
    }

    private static ScannerOrchestrator CreateSingleFindingOrchestrator()
    {
        const string sarif = """
            { "runs": [{ "results": [{ "ruleId": "AVD-AWS-0086", "level": "error", "message": { "text": "Public bucket" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 1 } } }] }] }] }
            """;

        return new ScannerOrchestrator(new SingleLocator(), new FixedRunner(new ProcessOutput(0, sarif, string.Empty)));
    }

    private sealed class SingleLocator : IScannerLocator
    {
        public string? FindExecutable(string name) => "/bin/trivy";
    }

    private sealed class FixedRunner(ProcessOutput output) : IProcessRunner
    {
        public Task<ProcessOutput> RunAsync(ProcessCommand command, CancellationToken cancellationToken = default) =>
            Task.FromResult(output);
    }

    private sealed class FakeChatClient(string responseText) : IChatClient
    {
        public int Calls { get; private set; }
        public string LastUserPrompt { get; private set; } = string.Empty;

        public Task<ChatResponse> GetResponseAsync(
            IEnumerable<ChatMessage> messages,
            ChatOptions? options = null,
            CancellationToken cancellationToken = default)
        {
            Calls++;
            LastUserPrompt = messages.FirstOrDefault(m => m.Role == ChatRole.User)?.Text ?? string.Empty;
            return Task.FromResult(new ChatResponse(new ChatMessage(ChatRole.Assistant, responseText)));
        }

        public async IAsyncEnumerable<ChatResponseUpdate> GetStreamingResponseAsync(
            IEnumerable<ChatMessage> messages,
            ChatOptions? options = null,
            [System.Runtime.CompilerServices.EnumeratorCancellation] CancellationToken cancellationToken = default)
        {
            await Task.CompletedTask;
            yield break;
        }

        public object? GetService(Type serviceType, object? serviceKey = null) => null;

        public void Dispose()
        {
        }
    }
}
