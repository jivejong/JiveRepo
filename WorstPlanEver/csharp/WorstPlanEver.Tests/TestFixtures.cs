using Microsoft.Extensions.AI;
using WorstPlanEver.Scanners;

namespace WorstPlanEver.Tests;

internal static class TestFixtures
{
    public const string SingleFindingSarif = """
        { "runs": [{ "results": [{ "ruleId": "AVD-AWS-0086", "level": "error", "message": { "text": "Public bucket" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 1 } } }] }] }] }
        """;

    public static DirectoryInfo CreateTempTerraformDir(string prefix, bool withTfFile)
    {
        DirectoryInfo dir = Directory.CreateTempSubdirectory(prefix);
        if (withTfFile)
        {
            File.WriteAllText(Path.Combine(dir.FullName, "main.tf"), "resource \"aws_s3_bucket\" \"b\" {}\n");
        }

        return dir;
    }

    public static DirectoryInfo CreateTempTerraformDir(string prefix, int lineCount)
    {
        DirectoryInfo dir = Directory.CreateTempSubdirectory(prefix);
        string content = string.Join("\n", Enumerable.Range(1, lineCount).Select(i => $"# line {i}"));
        File.WriteAllText(Path.Combine(dir.FullName, "main.tf"), content);
        return dir;
    }

    public static ScannerOrchestrator CreateSingleFindingOrchestrator(string sarif = SingleFindingSarif) =>
        new(new MapScannerLocator("/bin/tflint", "/bin/trivy"), new FixedProcessRunner(new ProcessOutput(0, sarif, string.Empty)));
}

internal sealed class MapScannerLocator(string? tflint, string? trivy) : IScannerLocator
{
    public string? FindExecutable(string name) => name switch
    {
        "tflint" => tflint,
        "trivy" => trivy,
        _ => null
    };
}

internal sealed class DelegateProcessRunner(Func<ProcessCommand, CancellationToken, Task<ProcessOutput>> handler) : IProcessRunner
{
    public Task<ProcessOutput> RunAsync(ProcessCommand command, CancellationToken cancellationToken = default) =>
        handler(command, cancellationToken);
}

internal sealed class FixedProcessRunner(ProcessOutput output) : IProcessRunner
{
    public Task<ProcessOutput> RunAsync(ProcessCommand command, CancellationToken cancellationToken = default) =>
        Task.FromResult(output);
}

internal sealed class FakeChatClient(string responseText) : IChatClient
{
    public int Calls { get; private set; }

    public Task<ChatResponse> GetResponseAsync(
        IEnumerable<ChatMessage> messages,
        ChatOptions? options = null,
        CancellationToken cancellationToken = default)
    {
        Calls++;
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
