using Microsoft.Extensions.AI;
using WorstPlanEver.Normalization;

namespace WorstPlanEver.Auditor;

public sealed class TerraformAuditor(IChatClient chatClient)
{
    public async Task<AuditReport> AuditAsync(
        CappedFindings cappedFindings,
        AudienceMode mode,
        CancellationToken cancellationToken = default)
    {
        string systemPrompt = PromptLoader.LoadSystemPrompt();
        string userPrompt = AuditRequestBuilder.BuildUserPrompt(cappedFindings, mode);

        ChatResponse response = await chatClient.GetResponseAsync(
            [
                new ChatMessage(ChatRole.System, systemPrompt),
                new ChatMessage(ChatRole.User, userPrompt)
            ],
            cancellationToken: cancellationToken);

        return AuditXmlParser.Parse(response.Text);
    }
}
