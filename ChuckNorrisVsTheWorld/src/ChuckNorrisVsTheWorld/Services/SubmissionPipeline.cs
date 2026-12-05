using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class SubmissionPipeline(Matcher matcher, IDefeatStore store)
{
    public async Task<SubmissionResult> SubmitAsync(SubmissionInput input)
    {
        if (string.IsNullOrWhiteSpace(input.Name))
            return new SubmissionResult(ErrorMessage: "Opponent name is required and cannot be empty or whitespace.");

        var match = await matcher.MatchAsync(input.Name);
        if (match is null)
            return new SubmissionResult(NoticeMessage: $"No match found yet for '{input.Name.Trim()}'. Miss generation arrives in a later slice.");

        int updatedCount = await store.IncrementChallengeCountAsync(match.Id);
        return new SubmissionResult(Outcome: OutcomeViewModel.FromRecord(match, updatedCount));
    }
}
