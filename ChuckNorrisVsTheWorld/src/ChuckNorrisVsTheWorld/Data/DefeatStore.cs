using ChuckNorrisVsTheWorld.Domain;
using Microsoft.Data.Sqlite;

namespace ChuckNorrisVsTheWorld.Data;

public sealed class DefeatStore(string connectionString) : IDefeatStore
{
    public async Task InitializeAsync()
    {
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            CREATE TABLE IF NOT EXISTS Defeats (
                Id INTEGER PRIMARY KEY AUTOINCREMENT,
                OpponentName TEXT NOT NULL,
                NormalizedName TEXT NOT NULL,
                OpponentDescription TEXT NOT NULL,
                Category TEXT NOT NULL,
                DefeatDate TEXT NOT NULL,
                MethodOfDefeat TEXT NOT NULL,
                TimeToDefeatMs INTEGER NOT NULL,
                OutcomeSummary TEXT NOT NULL,
                ChallengeCount INTEGER NOT NULL,
                Source TEXT NOT NULL,
                Embedding BLOB NULL
            );
            CREATE INDEX IF NOT EXISTS IX_Defeats_NormalizedName ON Defeats (NormalizedName);
            """;
        await cmd.ExecuteNonQueryAsync();
    }

    public async Task<int> GetCountAsync()
    {
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT COUNT(*) FROM Defeats;";
        return Convert.ToInt32(await cmd.ExecuteScalarAsync());
    }

    public async Task InsertAsync(DefeatRecord record, float[] embedding)
    {
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            INSERT INTO Defeats
                (OpponentName, NormalizedName, OpponentDescription, Category, DefeatDate,
                 MethodOfDefeat, TimeToDefeatMs, OutcomeSummary, ChallengeCount, Source, Embedding)
            VALUES
                ($name, $norm, $desc, $cat, $date, $method, $ms, $summary, $count, $source, $embedding);
            """;
        cmd.Parameters.AddWithValue("$name", record.OpponentName);
        cmd.Parameters.AddWithValue("$norm", record.NormalizedName);
        cmd.Parameters.AddWithValue("$desc", record.OpponentDescription);
        cmd.Parameters.AddWithValue("$cat", record.Category);
        cmd.Parameters.AddWithValue("$date", record.DefeatDate);
        cmd.Parameters.AddWithValue("$method", record.MethodOfDefeat);
        cmd.Parameters.AddWithValue("$ms", record.TimeToDefeatMs);
        cmd.Parameters.AddWithValue("$summary", record.OutcomeSummary);
        cmd.Parameters.AddWithValue("$count", record.ChallengeCount);
        cmd.Parameters.AddWithValue("$source", record.Source);
        cmd.Parameters.Add("$embedding", SqliteType.Blob).Value = ToBlob(embedding);
        await cmd.ExecuteNonQueryAsync();
    }

    public async Task InsertBatchAsync(IReadOnlyList<DefeatRecord> records, IReadOnlyList<float[]>? embeddings = null)
    {
        if (records.Count == 0) return;

        await using var conn = await OpenConnectionAsync();
        await using var tx = (SqliteTransaction)await conn.BeginTransactionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.Transaction = tx;
        cmd.CommandText = """
            INSERT INTO Defeats
                (OpponentName, NormalizedName, OpponentDescription, Category, DefeatDate,
                 MethodOfDefeat, TimeToDefeatMs, OutcomeSummary, ChallengeCount, Source, Embedding)
            VALUES
                ($name, $norm, $desc, $cat, $date, $method, $ms, $summary, $count, $source, $embedding);
            """;

        var pName = cmd.Parameters.Add("$name", SqliteType.Text);
        var pNorm = cmd.Parameters.Add("$norm", SqliteType.Text);
        var pDesc = cmd.Parameters.Add("$desc", SqliteType.Text);
        var pCat = cmd.Parameters.Add("$cat", SqliteType.Text);
        var pDate = cmd.Parameters.Add("$date", SqliteType.Text);
        var pMethod = cmd.Parameters.Add("$method", SqliteType.Text);
        var pMs = cmd.Parameters.Add("$ms", SqliteType.Integer);
        var pSummary = cmd.Parameters.Add("$summary", SqliteType.Text);
        var pCount = cmd.Parameters.Add("$count", SqliteType.Integer);
        var pSource = cmd.Parameters.Add("$source", SqliteType.Text);
        var pEmbedding = cmd.Parameters.Add("$embedding", SqliteType.Blob);

        for (int i = 0; i < records.Count; i++)
        {
            var r = records[i];
            pName.Value = r.OpponentName;
            pNorm.Value = r.NormalizedName;
            pDesc.Value = r.OpponentDescription;
            pCat.Value = r.Category;
            pDate.Value = r.DefeatDate;
            pMethod.Value = r.MethodOfDefeat;
            pMs.Value = r.TimeToDefeatMs;
            pSummary.Value = r.OutcomeSummary;
            pCount.Value = r.ChallengeCount;
            pSource.Value = r.Source;
            pEmbedding.Value = embeddings is not null && i < embeddings.Count ? ToBlob(embeddings[i]) : DBNull.Value;
            await cmd.ExecuteNonQueryAsync();
        }

        await tx.CommitAsync();
    }

    public async Task<IReadOnlyList<CategoryCount>> GetCategoryCountsAsync()
    {
        var counts = new Dictionary<string, int>(StringComparer.Ordinal);
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT Category, COUNT(*) FROM Defeats GROUP BY Category;";
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync())
        {
            counts[reader.GetString(0)] = reader.GetInt32(1);
        }

        return DefeatRecord.Categories
            .Select(c => new CategoryCount(c, counts.GetValueOrDefault(c, 0)))
            .ToArray();
    }

    public async Task<IReadOnlyList<YearCount>> GetDefeatsByYearAsync()
    {
        var results = new List<YearCount>();
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            SELECT CAST(substr(DefeatDate, 1, 4) AS INTEGER) AS Year, COUNT(*)
            FROM Defeats
            GROUP BY Year
            ORDER BY Year ASC;
            """;
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync())
            results.Add(new YearCount(reader.GetInt32(0), reader.GetInt32(1)));

        return results;
    }

    public async Task<IReadOnlyList<BucketCount>> GetTimeToDefeatBucketsAsync()
    {
        string[] labels = ["-500 to 0", "0 to 500", "500 to 1000", "1000 to 1500", "1500 to 2000", "2000 to 2500", "2500 to 3000"];
        var counts = new int[labels.Length];

        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            SELECT CASE
                WHEN TimeToDefeatMs < 0 THEN 0
                WHEN TimeToDefeatMs < 500 THEN 1
                WHEN TimeToDefeatMs < 1000 THEN 2
                WHEN TimeToDefeatMs < 1500 THEN 3
                WHEN TimeToDefeatMs < 2000 THEN 4
                WHEN TimeToDefeatMs < 2500 THEN 5
                ELSE 6
            END AS BucketIndex, COUNT(*)
            FROM Defeats
            GROUP BY BucketIndex;
            """;
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync())
            counts[reader.GetInt32(0)] = reader.GetInt32(1);

        return labels.Select((label, i) => new BucketCount(label, counts[i])).ToArray();
    }

    public async Task<ProfileStats> GetProfileStatsAsync()
    {
        await using var conn = await OpenConnectionAsync();

        await using var countCmd = conn.CreateCommand();
        countCmd.CommandText = "SELECT COUNT(*) FROM Defeats;";
        int totalDefeats = Convert.ToInt32(await countCmd.ExecuteScalarAsync());
        if (totalDefeats == 0)
            return new ProfileStats(0, null, null);

        FastestDefeat? fastest = null;
        await using (var fastestCmd = conn.CreateCommand())
        {
            fastestCmd.CommandText = """
                SELECT OpponentName, TimeToDefeatMs, DefeatDate
                FROM Defeats
                ORDER BY TimeToDefeatMs ASC, DefeatDate ASC, Id ASC
                LIMIT 1;
                """;
            await using var reader = await fastestCmd.ExecuteReaderAsync();
            if (await reader.ReadAsync())
                fastest = new FastestDefeat(reader.GetString(0), reader.GetInt32(1), reader.GetString(2));
        }

        await using var methodCmd = conn.CreateCommand();
        methodCmd.CommandText = """
            SELECT MethodOfDefeat
            FROM Defeats
            GROUP BY MethodOfDefeat
            ORDER BY COUNT(*) DESC, MethodOfDefeat COLLATE NOCASE ASC, MethodOfDefeat ASC
            LIMIT 1;
            """;
        string? mostFrequentMethod = (await methodCmd.ExecuteScalarAsync())?.ToString();

        return new ProfileStats(totalDefeats, fastest, mostFrequentMethod);
    }

    public async Task<IReadOnlyList<DefeatRecord>> GetQualifyingForRebuildAsync()
    {
        var records = new List<DefeatRecord>();
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            SELECT Id, OpponentName, NormalizedName, OpponentDescription, Category,
                   DefeatDate, MethodOfDefeat, TimeToDefeatMs, OutcomeSummary, ChallengeCount, Source
            FROM Defeats
            WHERE ChallengeCount > 3
            ORDER BY ChallengeCount DESC, Id ASC;
            """;
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync())
            records.Add(ReadRecord(reader));

        return records;
    }

    public async Task<IReadOnlyList<DefeatRecord>> GetAllAsync()
    {
        var records = new List<DefeatRecord>();
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            SELECT Id, OpponentName, NormalizedName, OpponentDescription, Category,
                   DefeatDate, MethodOfDefeat, TimeToDefeatMs, OutcomeSummary, ChallengeCount, Source
            FROM Defeats
            ORDER BY Id ASC;
            """;
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync())
            records.Add(ReadRecord(reader));

        return records;
    }

    public async Task<DefeatRecord?> FindByNormalizedNameAsync(string normalizedName)
    {
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            SELECT Id, OpponentName, NormalizedName, OpponentDescription, Category,
                   DefeatDate, MethodOfDefeat, TimeToDefeatMs, OutcomeSummary, ChallengeCount, Source
            FROM Defeats
            WHERE NormalizedName = $norm
            LIMIT 1;
            """;
        cmd.Parameters.AddWithValue("$norm", normalizedName);
        await using var reader = await cmd.ExecuteReaderAsync();
        return await reader.ReadAsync() ? ReadRecord(reader) : null;
    }

    public async Task<DefeatRecord?> FindByIdAsync(int id)
    {
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            SELECT Id, OpponentName, NormalizedName, OpponentDescription, Category,
                   DefeatDate, MethodOfDefeat, TimeToDefeatMs, OutcomeSummary, ChallengeCount, Source
            FROM Defeats
            WHERE Id = $id
            LIMIT 1;
            """;
        cmd.Parameters.AddWithValue("$id", id);
        await using var reader = await cmd.ExecuteReaderAsync();
        return await reader.ReadAsync() ? ReadRecord(reader) : null;
    }

    public async Task<IReadOnlyList<(int Id, float[] Vector)>> GetAllEmbeddingsAsync()
    {
        var results = new List<(int Id, float[] Vector)>();
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = "SELECT Id, Embedding FROM Defeats WHERE Embedding IS NOT NULL ORDER BY Id ASC;";
        await using var reader = await cmd.ExecuteReaderAsync();
        while (await reader.ReadAsync())
            results.Add((reader.GetInt32(0), FromBlob((byte[])reader.GetValue(1))));

        return results;
    }

    public async Task<int> IncrementChallengeCountAsync(int id)
    {
        await using var conn = await OpenConnectionAsync();
        await using var cmd = conn.CreateCommand();
        cmd.CommandText = """
            UPDATE Defeats
            SET ChallengeCount = ChallengeCount + 1
            WHERE Id = $id
            RETURNING ChallengeCount;
            """;
        cmd.Parameters.AddWithValue("$id", id);
        return Convert.ToInt32(await cmd.ExecuteScalarAsync());
    }

    private static DefeatRecord ReadRecord(SqliteDataReader reader) => new(
        reader.GetInt32(0),
        reader.GetString(1),
        reader.GetString(2),
        reader.GetString(3),
        reader.GetString(4),
        reader.GetString(5),
        reader.GetString(6),
        reader.GetInt32(7),
        reader.GetString(8),
        reader.GetInt32(9),
        reader.GetString(10));

    private static byte[] ToBlob(float[] vector)
    {
        var bytes = new byte[vector.Length * sizeof(float)];
        Buffer.BlockCopy(vector, 0, bytes, 0, bytes.Length);
        return bytes;
    }

    private static float[] FromBlob(byte[] bytes)
    {
        var vector = new float[bytes.Length / sizeof(float)];
        Buffer.BlockCopy(bytes, 0, vector, 0, bytes.Length);
        return vector;
    }

    private async Task<SqliteConnection> OpenConnectionAsync()
    {
        var conn = new SqliteConnection(connectionString);
        await conn.OpenAsync();
        return conn;
    }
}
