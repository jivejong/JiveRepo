using System.Globalization;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class SubmissionPipeline(
    Matcher matcher,
    IDefeatStore store,
    IGeminiClient gemini,
    IRecordValidator validator,
    ContentStore contentStore,
    DashboardState dashboardState)
{
    public async Task<SubmissionResult> SubmitAsync(SubmissionInput input)
    {
        if (string.IsNullOrWhiteSpace(input.Name))
            return new SubmissionResult(ErrorMessage: "Opponent name is required and cannot be empty or whitespace.");

        var match = await matcher.MatchAsync(input);
        if (match is null)
            return await GenerateAndStoreAsync(input);

        int updatedCount = await store.IncrementChallengeCountAsync(match.Id);
        return new SubmissionResult(Outcome: OutcomeViewModel.FromRecord(match, updatedCount));
    }

    private async Task<SubmissionResult> GenerateAndStoreAsync(SubmissionInput input)
    {
        var generated = await gemini.GenerateDefeatAsync(
            input,
            contentStore.LoadReferenceMarkdown(),
            contentStore.LoadForbiddenWords());

        string opponentName = input.Name.Trim();
        string description = string.IsNullOrWhiteSpace(input.Description)
            ? generated.OpponentDescription.Trim()
            : input.Description.Trim();

        var candidate = new DefeatRecord(
            Id: 0,
            OpponentName: opponentName,
            NormalizedName: DefeatRecord.NormalizeName(opponentName),
            OpponentDescription: description,
            Category: generated.Category.Trim(),
            DefeatDate: DateOnly.FromDateTime(DateTime.Today).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
            MethodOfDefeat: generated.MethodOfDefeat.Trim(),
            TimeToDefeatMs: generated.TimeToDefeatMs,
            OutcomeSummary: generated.OutcomeSummary.Trim(),
            ChallengeCount: 1,
            Source: "LlmGenerated");

        var validation = validator.Validate(candidate);
        if (!validation.IsValid)
            return new SubmissionResult(ErrorMessage: validation.ErrorMessage);

        float[] embedding = await gemini.EmbedAsync(DefeatRecord.FormatEmbeddingText(candidate.OpponentName, candidate.OpponentDescription));
        await store.InsertAsync(candidate, embedding);
        dashboardState.NotifyChanged();
        return new SubmissionResult(Outcome: OutcomeViewModel.FromRecord(candidate, candidate.ChallengeCount));
    }
}
