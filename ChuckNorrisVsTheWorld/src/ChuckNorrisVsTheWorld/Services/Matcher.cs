using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed class Matcher(IDefeatStore store, IGeminiClient gemini)
{
    public const float CosineThreshold = 0.68f;

    public async Task<DefeatRecord?> MatchAsync(SubmissionInput input)
    {
        var exact = await store.FindByNormalizedNameAsync(DefeatRecord.NormalizeName(input.Name));
        if (exact is not null) return exact;

        var candidates = await store.GetAllEmbeddingsAsync();
        if (candidates.Count == 0) return null;

        float[] query = await gemini.EmbedAsync(DefeatRecord.FormatEmbeddingText(input.Name, input.Description));
        int bestId = -1;
        float bestScore = float.NegativeInfinity;

        foreach (var (id, vector) in candidates)
        {
            float score = CosineSimilarity(query, vector);
            if (score > bestScore)
            {
                bestScore = score;
                bestId = id;
            }
        }

        return bestScore >= CosineThreshold ? await store.FindByIdAsync(bestId) : null;
    }

    private static float CosineSimilarity(float[] a, float[] b)
    {
        if (a.Length == 0 || a.Length != b.Length) return 0f;

        double dot = 0, normA = 0, normB = 0;
        for (int i = 0; i < a.Length; i++)
        {
            dot += (double)a[i] * b[i];
            normA += (double)a[i] * a[i];
            normB += (double)b[i] * b[i];
        }

        double denom = Math.Sqrt(normA) * Math.Sqrt(normB);
        return denom == 0 ? 0f : (float)(dot / denom);
    }
}
