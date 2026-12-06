using System.Globalization;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class SubmissionPipeline(
    Matcher matcher,
    DefeatStore store,
    JokeSourceClient jokeSource,
    GeminiClient gemini,
    RecordValidator validator,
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

        return jokeText is null
            ? await GenerateRecordAsync(input, reference, forbiddenWords)
            : await EnrichJokeRecordAsync(input, jokeText, reference, forbiddenWords);
    }

    private async Task<DefeatRecord> EnrichJokeRecordAsync(
        SubmissionInput input, string jokeText, string reference, IReadOnlyList<string> forbiddenWords)
    {
        var enriched = await gemini.EnrichJokeAsync(input, jokeText, reference, forbiddenWords);
        return NewRecord(input, enriched.OpponentDescription, enriched.Category, enriched.MethodOfDefeat,
            enriched.TimeToDefeatMs, jokeText, "ApiCanon");
    }

    private async Task<DefeatRecord> GenerateRecordAsync(
        SubmissionInput input, string reference, IReadOnlyList<string> forbiddenWords)
    {
        var generated = await gemini.GenerateDefeatAsync(input, reference, forbiddenWords);
        return NewRecord(input, generated.OpponentDescription, generated.Category, generated.MethodOfDefeat,
            generated.TimeToDefeatMs, generated.OutcomeSummary, "LlmGenerated");
    }

    private static DefeatRecord NewRecord(
        SubmissionInput input, string generatedDescription, string category, string method,
        int timeToDefeatMs, string outcomeSummary, string source)
    {
        string opponentName = input.Name.Trim();
        string description = string.IsNullOrWhiteSpace(input.Description) ? generatedDescription.Trim() : input.Description.Trim();

        return new DefeatRecord(
            Id: 0,
            OpponentName: opponentName,
            NormalizedName: DefeatRecord.NormalizeName(opponentName),
            OpponentDescription: description,
            Category: category.Trim(),
            DefeatDate: DateOnly.FromDateTime(DateTime.Today).ToString("yyyy-MM-dd", CultureInfo.InvariantCulture),
            MethodOfDefeat: method.Trim(),
            TimeToDefeatMs: timeToDefeatMs,
            OutcomeSummary: outcomeSummary.Trim(),
            ChallengeCount: 1,
            Source: source);
    }
}
