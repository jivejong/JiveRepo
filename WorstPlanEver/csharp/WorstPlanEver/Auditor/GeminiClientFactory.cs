using Google.GenAI;
using Microsoft.Extensions.AI;

namespace WorstPlanEver.Auditor;

public static class GeminiClientFactory
{
    public const string ApiKeyEnvironmentVariable = "GEMINI_API_KEY";

    public static IChatClient Create(string modelId, Func<string, string?>? getEnvironmentVariable = null)
    {
        Func<string, string?> lookup = getEnvironmentVariable ?? Environment.GetEnvironmentVariable;
        string? apiKey = lookup(ApiKeyEnvironmentVariable);

        if (string.IsNullOrWhiteSpace(apiKey))
        {
            throw new AuditFatalException($"Error: {ApiKeyEnvironmentVariable} environment variable is not set.");
        }

        return new Client(apiKey: apiKey).AsIChatClient(modelId);
    }
}
