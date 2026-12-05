using System.Data;
using System.Text.Json;
using Dapper;
using Npgsql;
using NpgsqlTypes;

namespace Federation;

sealed record Statement(string Sql, object Parameters);

sealed record SavedOutcome
{
    public required string RequestHash { get; init; }
    public required int StatusCode { get; init; }
    public required JsonElement ResponseBody { get; init; }
}

/// <summary>
/// Explicit SQL for bronze.federation_logs, its audit trail and its idempotency keys. Every method runs on the
/// caller's connection, and Npgsql enlists each command in that connection's open transaction.
/// </summary>
static class Store
{
    public const string Faction = "FEDERATION";

    static Store()
    {
        DefaultTypeMap.MatchNamesWithUnderscores = true;
        // Npgsql returns timestamptz as DateTime, which Dapper's built-in DateTimeOffset mapping cannot read.
        SqlMapper.RemoveTypeMap(typeof(DateTimeOffset));
        SqlMapper.AddTypeHandler(new TimestampHandler());
        SqlMapper.AddTypeHandler(new JsonbHandler());
    }

    public static Statement Insert(NewLog log) => new(
        "INSERT INTO bronze.federation_logs (sector, directive_code, alert_condition, hail_payload, logged_at) "
        + "VALUES (@Sector, @DirectiveCode, @AlertCondition, @HailPayload, @LoggedAt) RETURNING *",
        log);

    public static Statement Update(Guid id, int expectedVersion, LogChanges changes) => new(
        "UPDATE bronze.federation_logs SET "
        + "directive_code = COALESCE(@DirectiveCode, directive_code), "
        + "alert_condition = COALESCE(@AlertCondition, alert_condition), "
        + "hail_payload = COALESCE(@HailPayload, hail_payload), "
        + "version = version + 1 "
        + "WHERE id = @Id AND version = @ExpectedVersion RETURNING *",
        new
        {
            Id = id,
            ExpectedVersion = expectedVersion,
            changes.DirectiveCode,
            changes.AlertCondition,
            changes.HailPayload,
        });

    // Without ANALYZE the statement is only planned, never executed.
    public static Task<JsonElement> Explain(NpgsqlConnection connection, Statement statement) =>
        connection.QuerySingleAsync<JsonElement>("EXPLAIN (FORMAT JSON) " + statement.Sql, statement.Parameters);

    public static Task<IEnumerable<LogRecord>> FetchLogs(NpgsqlConnection connection) =>
        connection.QueryAsync<LogRecord>("SELECT * FROM bronze.federation_logs ORDER BY id");

    public static async Task<LogRecord> FetchLog(NpgsqlConnection connection, Guid id) =>
        await connection.QuerySingleOrDefaultAsync<LogRecord>(
            "SELECT * FROM bronze.federation_logs WHERE id = @id", new { id })
        ?? throw new Problem(404, $"Federation log {id} does not exist");

    public static Problem StaleVersion(LogRecord record, int expectedVersion) =>
        new(409, $"Federation log {record.Id} is at version {record.Version}, not {expectedVersion}");

    public static async Task<LogRecord> CreateLog(NpgsqlConnection connection, NewLog log, string traceId)
    {
        var statement = Insert(log);
        var record = await connection.QuerySingleAsync<LogRecord>(statement.Sql, statement.Parameters);
        await AppendAudit(connection, record, "CREATE", traceId, log);
        return record;
    }

    public static async Task<LogRecord> ChangeLog(
        NpgsqlConnection connection, Guid id, int expectedVersion, LogChanges changes, string action, string traceId)
    {
        var statement = Update(id, expectedVersion, changes);
        var record = await connection.QuerySingleOrDefaultAsync<LogRecord>(statement.Sql, statement.Parameters)
            ?? throw StaleVersion(await FetchLog(connection, id), expectedVersion);
        await AppendAudit(connection, record, action, traceId, changes);
        return record;
    }

    public static async Task<LogRecord> DeleteLog(
        NpgsqlConnection connection, Guid id, int expectedVersion, string traceId)
    {
        var record = await connection.QuerySingleOrDefaultAsync<LogRecord>(
                "DELETE FROM bronze.federation_logs WHERE id = @id AND version = @expectedVersion RETURNING *",
                new { id, expectedVersion })
            ?? throw StaleVersion(await FetchLog(connection, id), expectedVersion);
        await AppendAudit(connection, record, "DELETE", traceId, record);
        return record;
    }

    private static Task AppendAudit<TDiff>(
        NpgsqlConnection connection, LogRecord record, string action, string traceId, TDiff diff) =>
        connection.ExecuteAsync(
            "INSERT INTO bronze.audit_events (faction, entity_id, action, record_version, trace_id, diff_jsonb) "
            + "VALUES (@Faction, @EntityId, @action, @Version, @traceId, @Diff)",
            new
            {
                Faction,
                EntityId = record.Id.ToString(),
                action,
                record.Version,
                traceId,
                Diff = JsonSerializer.SerializeToElement(diff, Wire.Json),
            });

    // Held to commit, so a concurrent request with the same key waits and then replays.
    public static Task LockIdempotencyKey(NpgsqlConnection connection, string key) =>
        connection.ExecuteAsync(
            "SELECT pg_advisory_xact_lock(hashtextextended(@Name, 0))", new { Name = $"{Faction}:{key}" });

    public static Task<SavedOutcome?> FindSavedOutcome(NpgsqlConnection connection, string key) =>
        connection.QuerySingleOrDefaultAsync<SavedOutcome>(
            "SELECT request_hash, status_code, response_body FROM bronze.idempotency_keys "
            + "WHERE faction = @Faction AND idempotency_key = @key",
            new { Faction, key });

    public static Task SaveOutcome(NpgsqlConnection connection, string key, SavedOutcome outcome) =>
        connection.ExecuteAsync(
            "INSERT INTO bronze.idempotency_keys (faction, idempotency_key, request_hash, status_code, response_body) "
            + "VALUES (@Faction, @key, @RequestHash, @StatusCode, @ResponseBody)",
            new { Faction, key, outcome.RequestHash, outcome.StatusCode, outcome.ResponseBody });

    private sealed class TimestampHandler : SqlMapper.TypeHandler<DateTimeOffset>
    {
        public override DateTimeOffset Parse(object value) => new((DateTime)value);

        public override void SetValue(IDbDataParameter parameter, DateTimeOffset value) => parameter.Value = value;
    }

    private sealed class JsonbHandler : SqlMapper.TypeHandler<JsonElement>
    {
        public override JsonElement Parse(object value) => JsonElement.Parse((string)value);

        public override void SetValue(IDbDataParameter parameter, JsonElement value)
        {
            ((NpgsqlParameter)parameter).NpgsqlDbType = NpgsqlDbType.Jsonb;
            parameter.Value = value.GetRawText();
        }
    }
}
