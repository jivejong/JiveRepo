using WorstPlanEver.Cli;
using Xunit;

namespace WorstPlanEver.Tests;

[Trait("Category", "S005")]
public sealed class S005EndToEndRenderingTests
{
    [Fact]
    public async Task R008_EndToEndAnalyze_RendersFenceStrippedAuditReportAndAppliesExitGate()
    {
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s005-", withTfFile: true);
        try
        {
            const string fencedAiXml = """
                ```xml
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
                ```
                """;

            var chatClient = new FakeChatClient(fencedAiXml);
            var orchestrator = TestFixtures.CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exitCode = await CliApp.RunAsync(
                ["analyze", tempDir.FullName, "--fail-on", "high"],
                stdout,
                stderr,
                orchestrator,
                chatClient: chatClient);

            string output = stdout.ToString();
            Assert.Equal(1, exitCode);
            Assert.Equal(string.Empty, stderr.ToString());
            Assert.Equal(1, chatClient.Calls);
            Assert.Contains("Worst. Storage. Ever.", output);
            Assert.Contains("AVD-AWS-0086", output);
            Assert.Contains("acl = \"private\"", output);
            Assert.Contains("FAIL", output);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }
}
