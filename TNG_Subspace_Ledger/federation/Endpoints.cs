using System.Diagnostics;
using System.Text.Json;
using Npgsql;

namespace Federation;

static class Endpoints
{
    private const string Runtime = "csharp/aspnetcore";

    public static void MapRoutes(this WebApplication app)
    {
        app.MapGet("/health", CheckHealth);
        app.MapGet("/logs", ListLogs);
        app.MapGet("/logs/{rawId}", ReadLog);
        app.MapPost("/logs", CreateLog);
        app.MapPatch("/logs/{rawId}", UpdateLog);
        app.MapDelete("/logs/{rawId}", DeleteLog);
        app.MapPost("/simulate/create", SimulateCreate);
        app.MapPost("/simulate/escalate/{rawId}", SimulateEscalation);
    }

    private static async Task<IResult> CheckHealth(NpgsqlDataSource database)
    {
        try
        {
            // Discards connections a database restart left dead, so they are not mistaken for an outage.
            database.Clear();
            await using var command = database.CreateCommand("SELECT 1");
            await command.ExecuteScalarAsync();
        }
        catch (NpgsqlException)
        {
            throw new Problem(503, "operational data store is unreachable");
        }
        return Results.Json(new { Status = "healthy" }, Wire.Json);
    }

    private static async Task<IResult> ListLogs(NpgsqlDataSource database)
    {
        await using var connection = await database.OpenCheckedConnectionAsync();
        return Results.Json(await Store.FetchLogs(connection), Wire.Json);
    }

    private static async Task<IResult> ReadLog(string rawId, NpgsqlDataSource database)
    {
        var id = ParseLogId(rawId);
        await using var connection = await database.OpenCheckedConnectionAsync();
        return Results.Json(await Store.FetchLog(connection, id), Wire.Json);
    }

    private static async Task<IResult> CreateLog(HttpContext context, NpgsqlDataSource database)
    {
        var body = await ReadBody(context.Request);
        var newLog = NewLog.FromRequest(body);
        return await Idempotency.CommitOnce(database, context.Request, body, 201,
            async connection => await Store.CreateLog(connection, newLog, context.TraceIdentifier));
    }

    private static async Task<IResult> UpdateLog(string rawId, HttpContext context, NpgsqlDataSource database)
    {
        var body = await ReadBody(context.Request);
        var patch = LogPatch.FromRequest(body);
        var id = ParseLogId(rawId);
        return await Idempotency.CommitOnce(database, context.Request, body, 200,
            async connection => await Store.ChangeLog(
                connection, id, patch.Version, patch.Changes(), "PATCH", context.TraceIdentifier));
    }

    private static async Task<IResult> DeleteLog(string rawId, HttpContext context, NpgsqlDataSource database)
    {
        if (!int.TryParse(context.Request.Query["version"], out var version))
        {
            throw new Problem(422, "delete needs ?version= as a positive integer");
        }
        VersionedRequest.RequirePositive(version);
        var id = ParseLogId(rawId);
        var body = await ReadBody(context.Request);
        return await Idempotency.CommitOnce(database, context.Request, body, 200, async connection =>
        {
            var record = await Store.DeleteLog(connection, id, version, context.TraceIdentifier);
            return new
            {
                Status = "DELETED",
                RecordId = record.Id.ToString(),
                record.Version,
                TraceId = context.TraceIdentifier,
            };
        });
    }

    private static async Task<IResult> SimulateCreate(HttpContext context, NpgsqlDataSource database)
    {
        var startedAt = Stopwatch.GetTimestamp();
        var explain = ParseExplain(context.Request);
        var body = await ReadBody(context.Request);
        await using (var connection = await database.OpenCheckedConnectionAsync())
        {
            if (await Idempotency.FindReplay(connection, context.Request, body) is { } replay)
            {
                return replay;
            }
        }
        var synthesis = await Gemini.SynthesizeLog();
        return await Idempotency.CommitOnce(database, context.Request, body, 201, async connection =>
        {
            var persistingSince = Stopwatch.GetTimestamp();
            JsonElement? queryPlan = explain
                ? await Store.Explain(connection, Store.Insert(synthesis.Log))
                : null;
            var record = await Store.CreateLog(connection, synthesis.Log, context.TraceIdentifier);
            return ExecutionTrace(
                context.TraceIdentifier, "CREATED", record, synthesis.Metrics, startedAt, persistingSince, queryPlan);
        });
    }

    private static async Task<IResult> SimulateEscalation(
        string rawId, HttpContext context, NpgsqlDataSource database)
    {
        var startedAt = Stopwatch.GetTimestamp();
        var explain = ParseExplain(context.Request);
        var body = await ReadBody(context.Request);
        var expectedVersion = VersionedRequest.FromRequest(body).Version;
        var id = ParseLogId(rawId);
        LogRecord current;
        await using (var connection = await database.OpenCheckedConnectionAsync())
        {
            if (await Idempotency.FindReplay(connection, context.Request, body) is { } replay)
            {
                return replay;
            }
            // Checked before synthesis so a doomed request spends no tokens.
            current = await Store.FetchLog(connection, id);
        }
        if (current.Version != expectedVersion)
        {
            throw Store.StaleVersion(current, expectedVersion);
        }
        var synthesis = await Gemini.SynthesizeEscalation(current);
        return await Idempotency.CommitOnce(database, context.Request, body, 200, async connection =>
        {
            var persistingSince = Stopwatch.GetTimestamp();
            JsonElement? queryPlan = explain
                ? await Store.Explain(connection, Store.Update(id, expectedVersion, synthesis.Log))
                : null;
            var record = await Store.ChangeLog(
                connection, id, expectedVersion, synthesis.Log, "ESCALATE", context.TraceIdentifier);
            return ExecutionTrace(
                context.TraceIdentifier, "ESCALATED", record, synthesis.Metrics, startedAt, persistingSince,
                queryPlan);
        });
    }

    private static object ExecutionTrace(
        string traceId,
        string status,
        LogRecord record,
        SynthesisMetrics synthesis,
        long startedAt,
        long persistingSince,
        JsonElement? queryPlan)
    {
        var persistence = new Dictionary<string, object>
        {
            ["node"] = "3_DB_TRANSACTION",
            ["duration_ms"] = Timing.MillisecondsSince(persistingSince),
        };
        if (queryPlan is { } plan)
        {
            persistence["query_plan"] = plan;
        }
        return new
        {
            TraceId = traceId,
            Store.Faction,
            Runtime,
            TotalDurationMs = Timing.MillisecondsSince(startedAt),
            Outcome = new { Status = status, RecordId = record.Id.ToString(), record.Version, Record = record },
            PlanNodes = new object[]
            {
                new
                {
                    Node = "1_LLM_SYNTHESIS",
                    DurationMs = synthesis.CallMs,
                    synthesis.PromptTokens,
                    synthesis.CompletionTokens,
                    Gemini.MaxOutputTokens,
                },
                new { Node = "2_TYPE_BOUNDARY", DurationMs = synthesis.ValidationMs },
                persistence,
                // Assimilation is operator-triggered, so queuing does no work here.
                new { Node = "4_BORG_ASSIMILATION", DurationMs = 0, Status = "QUEUED_FOR_MANUAL_BATCH" },
            },
        };
    }

    private static Guid ParseLogId(string rawId) =>
        Guid.TryParse(rawId, out var id) ? id : throw new Problem(404, $"Federation log '{rawId}' does not exist");

    private static bool ParseExplain(HttpRequest request)
    {
        string? value = request.Query["explain"];
        if (value is null)
        {
            return false;
        }
        return bool.TryParse(value, out var explain) ? explain : throw new Problem(422, "explain must be true or false");
    }

    private static async Task<string> ReadBody(HttpRequest request)
    {
        using var reader = new StreamReader(request.Body);
        return await reader.ReadToEndAsync();
    }
}
