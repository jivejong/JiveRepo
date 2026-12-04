using WorstPlanEver.Auditor;
using WorstPlanEver.Cli;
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

    [Fact]
    public async Task R009_CliApp_ZeroFindings_MakesZeroAiCallsAndExits0()
    {
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s004-", withTfFile: false);
        try
        {
            var chatClient = new FakeChatClient("<unused />");
            var orchestrator = TestFixtures.CreateSingleFindingOrchestrator();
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
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s004-", withTfFile: true);
        try
        {
            var orchestrator = TestFixtures.CreateSingleFindingOrchestrator();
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
}
