using System.Xml.Linq;
using Microsoft.Extensions.AI;
using WorstPlanEver.Auditor;
using WorstPlanEver.Cli;
using WorstPlanEver.Normalization;
using WorstPlanEver.Scanners;
using Xunit;

namespace WorstPlanEver.Tests;

[Trait("Category", "S004")]
public sealed class S004AuditorTests
{
    [Fact]
    public void R010_PromptLoader_AssemblesEmbeddedPersonaGuardrail()
    {
        string prompt = PromptLoader.LoadSystemPrompt();

        Assert.Contains("Roast the ARTIFACT", prompt, StringComparison.Ordinal);
        Assert.Contains("<methodology_canon>", prompt, StringComparison.Ordinal);
        Assert.DoesNotContain("<!-- Include prompts/methodologies/persona-core.md here -->", prompt, StringComparison.Ordinal);
    }

    [Theory]
    [InlineData(AudienceMode.Dev, "dev")]
    [InlineData(AudienceMode.Ci, "ci")]
    public async Task R008_R012_R014_TerraformAuditor_SendsModeAndOmittedCountAndParsesFenceStrippedXml(
        AudienceMode mode,
        string expectedMode)
    {
        const string fencedXml = """
            ```xml
            <terraform_audit>
              <opening_roast>Worst. Bucket. Ever.</opening_roast>
              <findings>
                <finding rule_id="AVD-AWS-0086" file="main.tf" line="10">
                  <cbg_roast>Public S3 bucket detected at main.tf:10.</cbg_roast>
                  <recommended_fix><![CDATA[acl = "private"]]></recommended_fix>
                </finding>
              </findings>
              <verdict pass="false">Rejected due to public storage exposure.</verdict>
            </terraform_audit>
            ```
            """;

        var chatClient = new FakeChatClient(fencedXml);
        var finding = new NormalizedFinding(
            "trivy", "AVD-AWS-0086", Severity.High, "main.tf", 10, 10, "Public bucket", null, "10 | acl = \"public-read\"");
        var auditor = new TerraformAuditor(chatClient);

        AuditReport report = await auditor.AuditAsync(new CappedFindings([finding], 15), mode);

        Assert.Equal(1, chatClient.Calls);
        Assert.Contains("Roast the ARTIFACT", chatClient.LastSystemPrompt, StringComparison.Ordinal);
        XElement request = XDocument.Parse(chatClient.LastUserPrompt).Root!;
        Assert.Equal("audit_request", request.Name.LocalName);
        Assert.Equal(expectedMode, request.Attribute("mode")?.Value);
        Assert.Equal("15", request.Attribute("omitted_findings_count")?.Value);

        Assert.False(report.Pass);
        Assert.Equal("Worst. Bucket. Ever.", report.OpeningRoast);
        AuditFinding item = Assert.Single(report.Findings);
        Assert.Equal("AVD-AWS-0086", item.RuleId);
        Assert.Equal("acl = \"private\"", item.RecommendedFix);
    }

    [Theory]
    [InlineData("<terraform_audit><unclosed>")]
    [InlineData("<terraform_audit><opening_roast>Hi</opening_roast><findings /></terraform_audit>")]
    public async Task R008_CliApp_MalformedAiXml_WritesErrorToStderrAndExits2(string badResponse)
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            var chatClient = new FakeChatClient(badResponse);
            var orchestrator = CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(
                ["analyze", tempDir.FullName],
                stdout,
                stderr,
                orchestrator,
                chatClient: chatClient);

            Assert.Equal(2, exitCode);
            Assert.Equal(1, chatClient.Calls);
            Assert.Contains("AI", stderr.ToString(), StringComparison.OrdinalIgnoreCase);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Fact]
    public async Task R009_CliApp_ZeroFindings_MakesZeroAiCallsAndExits0()
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: false);
        try
        {
            var chatClient = new FakeChatClient("<unused />");
            var orchestrator = CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(
                ["analyze", tempDir.FullName],
                stdout,
                stderr,
                orchestrator,
                chatClient: chatClient,
                getEnvironmentVariable: _ => null);

            Assert.Equal(0, exitCode);
            Assert.Equal(0, chatClient.Calls);
            Assert.Contains("0 findings", stdout.ToString(), StringComparison.OrdinalIgnoreCase);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Fact]
    public async Task R008_CliApp_MissingGeminiApiKey_WritesErrorToStderrAndExits2()
    {
        DirectoryInfo tempDir = CreateTempTerraformDir(withTfFile: true);
        try
        {
            var orchestrator = CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(
                ["analyze", tempDir.FullName],
                stdout,
                stderr,
                orchestrator,
                chatClient: null,
                getEnvironmentVariable: _ => null);

            Assert.Equal(2, exitCode);
            Assert.Contains("GEMINI_API_KEY", stderr.ToString(), StringComparison.Ordinal);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    private static DirectoryInfo CreateTempTerraformDir(bool withTfFile)
    {
        DirectoryInfo dir = Directory.CreateTempSubdirectory("wpe-s004-");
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
        public string LastSystemPrompt { get; private set; } = string.Empty;
        public string LastUserPrompt { get; private set; } = string.Empty;

        public Task<ChatResponse> GetResponseAsync(
            IEnumerable<ChatMessage> messages,
            ChatOptions? options = null,
            CancellationToken cancellationToken = default)
        {
            Calls++;
            List<ChatMessage> list = messages.ToList();
            LastSystemPrompt = list.FirstOrDefault(m => m.Role == ChatRole.System)?.Text ?? string.Empty;
            LastUserPrompt = list.FirstOrDefault(m => m.Role == ChatRole.User)?.Text ?? string.Empty;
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
