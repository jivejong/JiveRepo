using System.Net.Http.Json;
using System.Text.Json.Serialization;

namespace ChuckNorrisVsTheWorld.Clients;

public sealed class GeminiClient(HttpClient httpClient, string? apiKey = null) : IGeminiClient
{
    public const string BaseUrl = "https://generativelanguage.googleapis.com/v1beta/";
    private const string EmbeddingModel = "gemini-embedding-001";
    private const int MaxBatchSize = 100;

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
}
