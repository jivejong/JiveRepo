using System.Globalization;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace Federation;

/// <summary>A failure that is returned to the caller as RFC 9457 problem details.</summary>
sealed class Problem(int status, string detail) : Exception(detail)
{
    public int Status { get; } = status;
}

static class Wire
{
    public static readonly JsonSerializerOptions Json = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.SnakeCaseLower,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        RespectNullableAnnotations = true,
        RespectRequiredConstructorParameters = true,
        // The reference service accepts "version": "1".
        NumberHandling = JsonNumberHandling.AllowReadingFromString,
        Converters = { new UtcTimestampConverter() },
    };

    public static T ParseRequest<T>(string body) where T : class
    {
        try
        {
            return JsonSerializer.Deserialize<T>(body, Json)
                ?? throw new Problem(422, "request body must be a JSON object");
        }
        catch (JsonException error)
        {
            throw new Problem(422, $"request body is invalid: {error.Message}");
        }
    }
}

sealed class UtcTimestampConverter : JsonConverter<DateTimeOffset>
{
    public override DateTimeOffset Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options)
    {
        // The parser would read a timestamp without an offset as local time, so the offset is checked too.
        if (reader.TokenType != JsonTokenType.String
            || !reader.TryGetDateTimeOffset(out var timestamp)
            || !Regex.IsMatch(reader.GetString()!, @"(Z|[+-]\d\d:\d\d)$"))
        {
            throw new JsonException("logged_at must be an ISO 8601 date and time ending in Z or +hh:mm");
        }
        return timestamp.ToUniversalTime();
    }

    public override void Write(Utf8JsonWriter writer, DateTimeOffset value, JsonSerializerOptions options) =>
        writer.WriteStringValue(
            value.UtcDateTime.ToString("yyyy-MM-dd'T'HH:mm:ss.FFFFFF'Z'", CultureInfo.InvariantCulture));
}

sealed record LogRecord
{
    public required Guid Id { get; init; }
    public required string Sector { get; init; }
    public required string DirectiveCode { get; init; }
    public required string AlertCondition { get; init; }
    public required JsonElement HailPayload { get; init; }
    public required DateTimeOffset LoggedAt { get; init; }
    public required int Version { get; init; }
    public required DateTimeOffset CreatedAt { get; init; }
    public required DateTimeOffset UpdatedAt { get; init; }
}

/// <summary>The mutable fields; null means the field is left as it is.</summary>
sealed record LogChanges(
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? DirectiveCode,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] string? AlertCondition,
    [property: JsonIgnore(Condition = JsonIgnoreCondition.WhenWritingNull)] JsonElement? HailPayload)
{
    public static readonly string[] AlertConditions = ["GREEN", "YELLOW", "RED"];

    public string? FindViolation()
    {
        if (DirectiveCode is "")
        {
            return "directive_code must not be empty";
        }
        if (AlertCondition is not null && !AlertConditions.Contains(AlertCondition))
        {
            return $"alert_condition must be one of {string.Join(", ", AlertConditions)}";
        }
        if (HailPayload is { ValueKind: not JsonValueKind.Object })
        {
            return "hail_payload must be a JSON object";
        }
        return null;
    }
}

sealed record NewLog(
    string Sector,
    string DirectiveCode,
    string AlertCondition,
    DateTimeOffset LoggedAt,
    JsonElement HailPayload = default)
{
    public static NewLog FromRequest(string body)
    {
        var log = Wire.ParseRequest<NewLog>(body);
        // Undefined means the field was omitted; an explicit null is rejected below.
        if (log.HailPayload.ValueKind == JsonValueKind.Undefined)
        {
            log = log with { HailPayload = JsonSerializer.SerializeToElement(new { }) };
        }
        return log.FindViolation() is { } violation ? throw new Problem(422, violation) : log;
    }

    public string? FindViolation() =>
        Sector is ""
            ? "sector must not be empty"
            : new LogChanges(DirectiveCode, AlertCondition, HailPayload).FindViolation();
}

sealed record LogPatch(
    int Version,
    string? DirectiveCode = null,
    string? AlertCondition = null,
    JsonElement? HailPayload = null)
{
    public static LogPatch FromRequest(string body)
    {
        var patch = Wire.ParseRequest<LogPatch>(body);
        using var document = JsonDocument.Parse(body);
        var hasNull = document.RootElement.EnumerateObject()
            .Any(field => field.Value.ValueKind == JsonValueKind.Null);
        if (hasNull || patch.Changes() == new LogChanges(null, null, null))
        {
            throw new Problem(422, "an update needs version plus at least one mutable field, none of them null");
        }
        VersionedRequest.RequirePositive(patch.Version);
        return patch.Changes().FindViolation() is { } violation ? throw new Problem(422, violation) : patch;
    }

    public LogChanges Changes() => new(DirectiveCode, AlertCondition, HailPayload);
}

sealed record VersionedRequest(int Version)
{
    public static VersionedRequest FromRequest(string body)
    {
        var request = Wire.ParseRequest<VersionedRequest>(body);
        RequirePositive(request.Version);
        return request;
    }

    public static void RequirePositive(int version)
    {
        if (version < 1)
        {
            throw new Problem(422, "version must be a positive integer");
        }
    }
}
