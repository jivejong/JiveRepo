using System.Net.Http.Json;
using System.Text.Json;
using System.Text.Json.Serialization;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Clients;

public sealed class GeminiClient(HttpClient httpClient, string? apiKey = null) : IGeminiClient
{
    public const string BaseUrl = "https://generativelanguage.googleapis.com/v1beta/";
    private const string EmbeddingModel = "gemini-embedding-001";
    private const string GenerationModel = "gemini-3.1-flash-lite";
    private const int MaxBatchSize = 100;
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };

    public async Task<float[]> EmbedAsync(string text, CancellationToken cancellationToken = default)
    {
        var payload = new { content = new { parts = new[] { new { text } } } };
        var body = await PostJsonAsync<EmbedResponse>($"models/{EmbeddingModel}:embedContent", payload, cancellationToken);
        return body.Embedding?.Values ?? throw new InvalidOperationException("Gemini embedContent response missed embedding.values.");
    }

    public async Task<IReadOnlyList<float[]>> BatchEmbedAsync(
        IReadOnlyList<string> texts,
        CancellationToken cancellationToken = default)
    {
        if (texts.Count == 0) return [];

        var results = new List<float[]>(texts.Count);
        foreach (string[] chunk in texts.Chunk(MaxBatchSize))
        {
            var payload = new
            {
                requests = chunk.Select(t => new
                {
                    model = $"models/{EmbeddingModel}",
                    content = new { parts = new[] { new { text = t } } }
                }).ToArray()
            };

            var body = await PostJsonAsync<BatchEmbedResponse>($"models/{EmbeddingModel}:batchEmbedContents", payload, cancellationToken);
            if (body.Embeddings is null || body.Embeddings.Length != chunk.Length)
                throw new InvalidOperationException($"Gemini batchEmbedContents returned {body.Embeddings?.Length ?? 0} embeddings for {chunk.Length} texts.");

            results.AddRange(body.Embeddings.Select(e => e.Values));
        }

        return results;
    }

    public Task<GeneratedDefeatDto> GenerateDefeatAsync(
        SubmissionInput input,
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords,
        CancellationToken cancellationToken = default)
    {
        var payload = BuildGenerateDefeatPayload(input, referenceMarkdown, forbiddenWords);
        return GenerateStructuredJsonAsync<GeneratedDefeatDto>(payload, cancellationToken);
    }

    public Task<JokeEnrichmentDto> EnrichJokeAsync(
        SubmissionInput input,
        string jokeText,
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords,
        CancellationToken cancellationToken = default)
    {
        var payload = BuildEnrichJokePayload(input, jokeText, referenceMarkdown, forbiddenWords);
        return GenerateStructuredJsonAsync<JokeEnrichmentDto>(payload, cancellationToken);
    }

    public Task<RebuildResultDto> RebuildLoreAndProfileAsync(
        string referenceMarkdown,
        string currentLore,
        IReadOnlyList<DefeatRecord> qualifyingRecords,
        IReadOnlyList<string> forbiddenWords,
        CancellationToken cancellationToken = default)
    {
        var payload = BuildRebuildPayload(referenceMarkdown, currentLore, qualifyingRecords, forbiddenWords);
        return GenerateStructuredJsonAsync<RebuildResultDto>(payload, cancellationToken);
    }

    private async Task<T> GenerateStructuredJsonAsync<T>(object payload, CancellationToken cancellationToken)
    {
        var body = await PostJsonAsync<GenerateContentResponse>($"models/{GenerationModel}:generateContent", payload, cancellationToken);
        string? rawJson = body.Candidates?.FirstOrDefault()?.Content?.Parts?.FirstOrDefault()?.Text;
        if (string.IsNullOrWhiteSpace(rawJson))
            throw new InvalidOperationException("Gemini generateContent response missed candidate JSON text.");

        return JsonSerializer.Deserialize<T>(rawJson, JsonOptions)
            ?? throw new InvalidOperationException($"Gemini generateContent returned null {typeof(T).Name} JSON.");
    }

    private static object BuildGenerateDefeatPayload(
        SubmissionInput input,
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords)
    {
        string userPrompt = string.IsNullOrWhiteSpace(input.Description)
            ? $"OpponentName: {input.Name.Trim()}\nNo description was supplied; write a concise opponentDescription."
            : $"OpponentName: {input.Name.Trim()}\nOpponentDescription: {input.Description.Trim()}";

        return BuildStructuredGenerationPayload(
            referenceMarkdown,
            forbiddenWords,
            userPrompt,
            new
            {
                opponentDescription = new { type = "STRING" },
                category = new { type = "STRING", @enum = DefeatRecord.Categories },
                methodOfDefeat = new { type = "STRING" },
                timeToDefeatMs = new { type = "INTEGER" },
                outcomeSummary = new { type = "STRING" }
            },
            ["opponentDescription", "category", "methodOfDefeat", "timeToDefeatMs", "outcomeSummary"]);
    }

    private static object BuildEnrichJokePayload(
        SubmissionInput input,
        string jokeText,
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords)
    {
        string descLine = string.IsNullOrWhiteSpace(input.Description)
            ? "No description was supplied; write a concise opponentDescription."
            : $"OpponentDescription: {input.Description.Trim()}";

        string userPrompt = $"OpponentName: {input.Name.Trim()}\n{descLine}\nCanonicalJokeOutcome: {jokeText}";

        return BuildStructuredGenerationPayload(
            referenceMarkdown,
            forbiddenWords,
            userPrompt,
            new
            {
                opponentDescription = new { type = "STRING" },
                category = new { type = "STRING", @enum = DefeatRecord.Categories },
                methodOfDefeat = new { type = "STRING" },
                timeToDefeatMs = new { type = "INTEGER" }
            },
            ["opponentDescription", "category", "methodOfDefeat", "timeToDefeatMs"]);
    }

    private static object BuildRebuildPayload(
        string referenceMarkdown,
        string currentLore,
        IReadOnlyList<DefeatRecord> qualifyingRecords,
        IReadOnlyList<string> forbiddenWords)
    {
        string citedIds = string.Join(", ", ContentStore.ExtractReferenceIds(currentLore).OrderBy(id => id, StringComparer.Ordinal));
        string recordsBlock = qualifyingRecords.Count == 0
            ? "None"
            : string.Join("\n", qualifyingRecords.Select(r => $"- {r.OpponentName} (Challenges: {r.ChallengeCount}): {r.OutcomeSummary}"));

        string userPrompt = $"""
            Rebuild the Chuck Norris lore narrative (`loreMarkdown`) and the four changeable profile lists (`abilities`, `notableFeats`, `notableTraits`, `otherSignatureMoves`).
            CRITICAL RULES:
            1. Do NOT summarize, condense, or omit any section, fact, or Reference tag from `Current Lore.md`. Preserve its full multi-section narrative structure and length.
            2. `loreMarkdown` MUST retain EVERY SINGLE cited Reference ID in bracketed tag form (`[F17]` or `\[F17\]`): {citedIds}.
            3. Weave all qualifying defeat records (ChallengeCount > 3) into the lore narrative and profile lists:
            {recordsBlock}
            4. Strictly remove EVERY forbidden word ({string.Join(", ", forbiddenWords)}) from `loreMarkdown` and all profile lists—even in benign idioms (e.g., replace "ties his shoes" with "laces his shoes", "does not lose" with "remains undefeated", "sun loses" with "sun concedes").
            5. Do NOT include "Roundhouse Kick" in `otherSignatureMoves`.

            Current Lore.md:
            {currentLore}
            """;

        return BuildStructuredGenerationPayload(
            referenceMarkdown,
            forbiddenWords,
            userPrompt,
            new
            {
                loreMarkdown = new { type = "STRING" },
                abilities = new { type = "ARRAY", items = new { type = "STRING" } },
                notableFeats = new { type = "ARRAY", items = new { type = "STRING" } },
                notableTraits = new { type = "ARRAY", items = new { type = "STRING" } },
                otherSignatureMoves = new { type = "ARRAY", items = new { type = "STRING" } }
            },
            ["loreMarkdown", "abilities", "notableFeats", "notableTraits", "otherSignatureMoves"]);
    }

    private static object BuildStructuredGenerationPayload(
        string referenceMarkdown,
        IReadOnlyList<string> forbiddenWords,
        string userPrompt,
        object properties,
        string[] required)
    {
        string forbiddenList = string.Join(", ", forbiddenWords);
        string systemPrompt = $"""
            You generate canonical Chuck Norris defeat records grounded in the Reference below.
            Dominance invariant: Chuck Norris ALWAYS wins effortlessly; he never loses, struggles, draws, or lets an opponent escape.
            timeToDefeatMs MUST be an integer from -500 to 3000 (negative means Chuck defeated the opponent before arriving).
            Never use ANY of these forbidden words anywhere in ANY output field (even in unrelated idioms): {forbiddenList}.
            Reference:
            {referenceMarkdown}
            """;

        return new
        {
            systemInstruction = new { parts = new[] { new { text = systemPrompt } } },
            contents = new[] { new { role = "user", parts = new[] { new { text = userPrompt } } } },
            generationConfig = new
            {
                maxOutputTokens = 8192,
                responseMimeType = "application/json",
                responseSchema = new
                {
                    type = "OBJECT",
                    properties,
                    required
                }
            }
        };
    }

    private async Task<TResponse> PostJsonAsync<TResponse>(string endpoint, object payload, CancellationToken cancellationToken)
    {
        using var request = new HttpRequestMessage(HttpMethod.Post, endpoint)
        {
            Content = JsonContent.Create(payload)
        };
        request.Headers.Add("x-goog-api-key", ResolveApiKey());

        using var response = await httpClient.SendAsync(request, cancellationToken);
        if (!response.IsSuccessStatusCode)
        {
            string detail = await response.Content.ReadAsStringAsync(cancellationToken);
            string snippet = detail.Length > 200 ? detail[..200] : detail;
            throw new HttpRequestException($"Gemini '{endpoint}' failed with HTTP {(int)response.StatusCode}: {snippet}");
        }

        return await response.Content.ReadFromJsonAsync<TResponse>(cancellationToken: cancellationToken)
            ?? throw new InvalidOperationException($"Gemini '{endpoint}' returned an empty JSON payload.");
    }

    private string ResolveApiKey()
    {
        string? resolved = apiKey ?? Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        if (string.IsNullOrWhiteSpace(resolved))
            throw new InvalidOperationException("GEMINI_API_KEY environment variable is not set.");

        return resolved.Trim();
    }

    private sealed record EmbedResponse([property: JsonPropertyName("embedding")] EmbeddingValues? Embedding);
    private sealed record BatchEmbedResponse([property: JsonPropertyName("embeddings")] EmbeddingValues[]? Embeddings);
    private sealed record EmbeddingValues([property: JsonPropertyName("values")] float[] Values);
    private sealed record GenerateContentResponse([property: JsonPropertyName("candidates")] Candidate[]? Candidates);
    private sealed record Candidate([property: JsonPropertyName("content")] CandidateContent? Content);
    private sealed record CandidateContent([property: JsonPropertyName("parts")] CandidatePart[]? Parts);
    private sealed record CandidatePart([property: JsonPropertyName("text")] string? Text);
}
