using System.Globalization;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class SubmissionPipeline(
    Matcher matcher,
    IDefeatStore store,
    IJokeSourceClient jokeSource,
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
            return await CreateAndStoreOnMissAsync(input);

        int updatedCount = await store.IncrementChallengeCountAsync(match.Id);
        return new SubmissionResult(Outcome: OutcomeViewModel.FromRecord(match, updatedCount));
    }

    private async Task<SubmissionResult> CreateAndStoreOnMissAsync(SubmissionInput input)
    {
        var candidate = await BuildCandidateRecordAsync(input);
        var validation = validator.Validate(candidate);
        if (!validation.IsValid)
            return new SubmissionResult(ErrorMessage: validation.ErrorMessage);

        float[] embedding = await gemini.EmbedAsync(DefeatRecord.FormatEmbeddingText(candidate.OpponentName, candidate.OpponentDescription));
        await store.InsertAsync(candidate, embedding);
        dashboardState.NotifyChanged();
        return new SubmissionResult(Outcome: OutcomeViewModel.FromRecord(candidate, candidate.ChallengeCount));
    }

    private async Task<DefeatRecord> BuildCandidateRecordAsync(SubmissionInput input)
    {
        string reference = contentStore.LoadReferenceMarkdown();
        IReadOnlyList<string> forbiddenWords = contentStore.LoadForbiddenWords();
        string? jokeText = await jokeSource.FindUsableJokeAsync(input.Name);

        string generatedDesc;
        string category;
        string method;
        int timeMs;
        string outcomeSummary;
        string source;

        if (jokeText is not null)
        {
            var enriched = await gemini.EnrichJokeAsync(input, jokeText, reference, forbiddenWords);
            (generatedDesc, category, method, timeMs, outcomeSummary, source) =
                (enriched.OpponentDescription, enriched.Category, enriched.MethodOfDefeat, enriched.TimeToDefeatMs, jokeText, "ApiCanon");
        }
        else
        {
            var generated = await gemini.GenerateDefeatAsync(input, reference, forbiddenWords);
            (generatedDesc, category, method, timeMs, outcomeSummary, source) =
                (generated.OpponentDescription, generated.Category, generated.MethodOfDefeat, generated.TimeToDefeatMs, generated.OutcomeSummary, "LlmGenerated");
        }

        string opponentName = input.Name.Trim();
        string description = string.IsNullOrWhiteSpace(input.Description) ? generatedDesc.Trim() : input.Description.Trim();

        return new DefeatRecord(
            Id: 0,
            OpponentName: opponentName,
            NormalizedName: DefeatRecord.NormalizeName(opponentName),
            OpponentDescription: description,
            Category: category.Trim(),
            DefeatDate: DateOnly.FromDateTime(DateTime.Today).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
            MethodOfDefeat: method.Trim(),
            TimeToDefeatMs: timeMs,
            OutcomeSummary: outcomeSummary.Trim(),
            ChallengeCount: 1,
            Source: source);
    }
}
