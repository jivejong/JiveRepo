using System.Globalization;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using CsvHelper;

namespace ChuckNorrisVsTheWorld.Cli;

public sealed class IngestRunner(IDefeatStore store, IGeminiClient gemini)
{
    public async Task<(bool Inserted, int Count, string Message)> RunAsync(string csvPath)
    {
        if (!File.Exists(csvPath))
            throw new FileNotFoundException($"Seed CSV file not found: {csvPath}", csvPath);

        await store.InitializeAsync();
        int existing = await store.GetCountAsync();
        if (existing > 0)
            return (false, existing, $"Dataset is already seeded with {existing} records. No records were added.");

        using var reader = new StreamReader(csvPath);
        using var csv = new CsvReader(reader, CultureInfo.InvariantCulture);

        var records = csv.GetRecords<SeedRow>()
            .Select(r => new DefeatRecord(
                0,
                r.OpponentName,
                DefeatRecord.NormalizeName(r.OpponentName),
                r.OpponentDescription,
                r.Category,
                r.DefeatDate,
                r.MethodOfDefeat,
                r.TimeToDefeatMs,
                r.OutcomeSummary,
                ChallengeCount: 0,
                Source: "CanonicalSeed"))
            .ToArray();

        string[] texts = records
            .Select(r => DefeatRecord.FormatEmbeddingText(r.OpponentName, r.OpponentDescription))
            .ToArray();
        var embeddings = await gemini.BatchEmbedAsync(texts);

        await store.InsertBatchAsync(records, embeddings);
        return (true, records.Length, $"Ingested {records.Length} seed records.");
    }

    private sealed record SeedRow(
        string OpponentName,
        string OpponentDescription,
        string Category,
        string DefeatDate,
        string MethodOfDefeat,
        int TimeToDefeatMs,
        string OutcomeSummary);
}
