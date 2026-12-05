using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Clients;

public interface IGeminiClient
{
    Task<float[]> EmbedAsync(string text, CancellationToken cancellationToken = default);
    Task<IReadOnlyList<float[]>> BatchEmbedAsync(IReadOnlyList<string> texts, CancellationToken cancellationToken = default);
    Task<GeneratedDefeatDto> GenerateDefeatAsync(
        SubmissionInput input,
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords,
        CancellationToken cancellationToken = default);
    Task<JokeEnrichmentDto> EnrichJokeAsync(
        SubmissionInput input,
        string jokeText,
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords,
        CancellationToken cancellationToken = default);
    Task<RebuildResultDto> RebuildLoreAndProfileAsync(
        string referenceMarkdown,
        string currentLore,
        IReadOnlyList<DefeatRecord> qualifyingRecords,
        IReadOnlyList<string> forbiddenWords,
        CancellationToken cancellationToken = default);
}
