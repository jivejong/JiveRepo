using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using Npgsql;

namespace Federation;

static class Idempotency
{
    /// <summary>Runs one mutation and its idempotency record in a single transaction.</summary>
    public static async Task<IResult> CommitOnce(
        NpgsqlDataSource database,
        HttpRequest request,
        string body,
        int statusCode,
        Func<NpgsqlConnection, Task<object>> mutate)
    {
        string? key = request.Headers["Idempotency-Key"];
        await using var connection = await database.OpenCheckedConnectionAsync();
        await using var transaction = await connection.BeginTransactionAsync();
        if (!string.IsNullOrEmpty(key))
        {
            await Store.LockIdempotencyKey(connection, key);
        }
        if (await FindReplay(connection, request, body) is { } replay)
        {
            return replay;
        }
        var response = JsonSerializer.SerializeToElement(await mutate(connection), Wire.Json);
        if (!string.IsNullOrEmpty(key))
        {
            var outcome = new SavedOutcome
            {
                RequestHash = HashRequest(request, body),
                StatusCode = statusCode,
                ResponseBody = response,
            };
            await Store.SaveOutcome(connection, key, outcome);
        }
        await transaction.CommitAsync();
        return Results.Json(response, statusCode: statusCode);
    }

    public static async Task<IResult?> FindReplay(NpgsqlConnection connection, HttpRequest request, string body)
    {
        string? key = request.Headers["Idempotency-Key"];
        if (string.IsNullOrEmpty(key) || await Store.FindSavedOutcome(connection, key) is not { } saved)
        {
            return null;
        }
        if (saved.RequestHash != HashRequest(request, body))
        {
            throw new Problem(422, $"Idempotency-Key '{key}' was already used for a different request");
        }
        return Results.Json(saved.ResponseBody, statusCode: saved.StatusCode);
    }

    private static string HashRequest(HttpRequest request, string body)
    {
        var query = request.QueryString.Value?.TrimStart('?');
        var canonicalRequest = $"{request.Method}|{request.Path}|{query}|{Canonicalize(body)}";
        return Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(canonicalRequest)));
    }

    private static string Canonicalize(string body)
    {
        if (body.Length == 0)
        {
            return "";
        }
        try
        {
            using var document = JsonDocument.Parse(body);
            using var buffer = new MemoryStream();
            using (var writer = new Utf8JsonWriter(buffer))
            {
                WriteWithSortedKeys(writer, document.RootElement);
            }
            return Encoding.UTF8.GetString(buffer.ToArray());
        }
        catch (JsonException error)
        {
            throw new Problem(422, $"request body is not valid JSON: {error.Message}");
        }
    }

    private static void WriteWithSortedKeys(Utf8JsonWriter writer, JsonElement element)
    {
        switch (element.ValueKind)
        {
            case JsonValueKind.Object:
                writer.WriteStartObject();
                foreach (var field in element.EnumerateObject().OrderBy(field => field.Name, StringComparer.Ordinal))
                {
                    writer.WritePropertyName(field.Name);
                    WriteWithSortedKeys(writer, field.Value);
                }
                writer.WriteEndObject();
                break;
            case JsonValueKind.Array:
                writer.WriteStartArray();
                foreach (var item in element.EnumerateArray())
                {
                    WriteWithSortedKeys(writer, item);
                }
                writer.WriteEndArray();
                break;
            default:
                element.WriteTo(writer);
                break;
        }
    }
}
