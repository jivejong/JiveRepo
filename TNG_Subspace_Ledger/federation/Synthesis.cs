using System.Diagnostics;
using System.Text;
using System.Text.Json;

namespace Federation;

sealed record SynthesisMetrics(double CallMs, double ValidationMs, int PromptTokens, int CompletionTokens);

sealed record Synthesis<TLog>(TLog Log, SynthesisMetrics Metrics);

static class Timing
{
    public static double MillisecondsSince(long timestamp) =>
        Math.Round(Stopwatch.GetElapsedTime(timestamp).TotalMilliseconds, 3);
}

/// <summary>Direct HTTPS synthesis with Gemini. Any unusable outcome becomes an upstream Problem.</summary>
static class Gemini
{
    public const int MaxOutputTokens = 512;

    private const string Model = "gemini-3.1-flash-lite";
    private const string DefaultBaseUrl = "https://generativelanguage.googleapis.com";
    private const string CreatePrompt =
        "Invent one Starfleet log entry.\nBe brief; logged_at is a UTC date-time ending in Z.";
    private const string EscalationPrompt =
        "Escalate this Starfleet log: raise the stakes with a new directive_code, alert_condition and "
        + "hail_payload. Be brief.\n";
    private static readonly TimeSpan Deadline = TimeSpan.FromSeconds(30);
    private static readonly HttpClient Client = new();

    private static readonly Dictionary<string, object> EscalationProperties = new()
    {
        ["directive_code"] = new { type = "string", maxLength = 40 },
        ["alert_condition"] = new { type = "string", @enum = LogChanges.AlertConditions },
        ["hail_payload"] = new
        {
            type = "object",
            properties = new
            {
                vessel = new { type = "string", maxLength = 40 },
                message = new { type = "string", maxLength = 160 },
            },
            required = new[] { "vessel", "message" },
        },
    };

    private static readonly Dictionary<string, object> CreateProperties = new(EscalationProperties)
    {
        ["sector"] = new { type = "string", maxLength = 40 },
        ["logged_at"] = new { type = "string", format = "date-time" },
    };

    private sealed record HailMessage(string Vessel, string Message);

    private sealed record SynthesizedLog(
        string Sector, string DirectiveCode, string AlertCondition, HailMessage HailPayload, DateTimeOffset LoggedAt);

    private sealed record SynthesizedEscalation(string DirectiveCode, string AlertCondition, HailMessage HailPayload);

    private sealed record Reply(Candidate[] Candidates, TokenUsage UsageMetadata);

    private sealed record Candidate(string FinishReason, Content? Content = null);

    private sealed record Content(Part[] Parts);

    private sealed record Part(string Text);

    private sealed record TokenUsage(int PromptTokenCount, int CandidatesTokenCount);

    private static readonly JsonSerializerOptions ReplyJson = new(JsonSerializerDefaults.Web)
    {
        RespectNullableAnnotations = true,
        RespectRequiredConstructorParameters = true,
    };

    public static Task<Synthesis<NewLog>> SynthesizeLog() =>
        Synthesize(CreatePrompt, CreateProperties, (SynthesizedLog log) =>
        {
            var newLog = new NewLog(
                log.Sector, log.DirectiveCode, log.AlertCondition, log.LoggedAt, AsHailPayload(log.HailPayload));
            return newLog.FindViolation() is { } violation ? throw InvalidPayload(violation) : newLog;
        });

    public static Task<Synthesis<LogChanges>> SynthesizeEscalation(LogRecord current)
    {
        var fields = JsonSerializer.SerializeToElement(current, Wire.Json);
        var shownFields = CreateProperties.Keys.ToDictionary(name => name, name => fields.GetProperty(name));
        return Synthesize(
            EscalationPrompt + JsonSerializer.Serialize(shownFields),
            EscalationProperties,
            (SynthesizedEscalation escalation) =>
            {
                var changes = new LogChanges(
                    escalation.DirectiveCode, escalation.AlertCondition, AsHailPayload(escalation.HailPayload));
                return changes.FindViolation() is { } violation ? throw InvalidPayload(violation) : changes;
            });
    }

    private static async Task<Synthesis<TLog>> Synthesize<TSynthesized, TLog>(
        string prompt, Dictionary<string, object> properties, Func<TSynthesized, TLog> accept)
        where TSynthesized : class
    {
        var calledAt = Stopwatch.GetTimestamp();
        var replyText = await Post(prompt, properties);
        var callMs = Timing.MillisecondsSince(calledAt);
        var receivedAt = Stopwatch.GetTimestamp();
        var (text, usage) = ParseReply(replyText);
        var log = accept(Parse<TSynthesized>(text, Wire.Json));
        var metrics = new SynthesisMetrics(
            callMs, Timing.MillisecondsSince(receivedAt), usage.PromptTokenCount, usage.CandidatesTokenCount);
        return new Synthesis<TLog>(log, metrics);
    }

    private static async Task<string> Post(string prompt, Dictionary<string, object> properties)
    {
        using var deadline = new CancellationTokenSource(Deadline);
        using var response = await Send(BuildRequest(prompt, properties), deadline.Token);
        if (!response.IsSuccessStatusCode)
        {
            var code = (int)response.StatusCode;
            throw new Problem(code is 429 or 503 ? 503 : 502, $"Gemini {Model} returned HTTP {code}");
        }
        try
        {
            return await response.Content.ReadAsStringAsync(deadline.Token);
        }
        catch (OperationCanceledException)
        {
            throw new Problem(503, $"Gemini {Model} timed out");
        }
        catch (Exception error) when (error is HttpRequestException or IOException)
        {
            throw new Problem(502, $"Gemini {Model} sent a broken HTTP reply: {error.Message}");
        }
    }

    private static HttpRequestMessage BuildRequest(string prompt, Dictionary<string, object> properties)
    {
        var body = new
        {
            contents = new[] { new { parts = new[] { new { text = prompt } } } },
            generationConfig = new
            {
                maxOutputTokens = MaxOutputTokens,
                thinkingConfig = new { thinkingLevel = "minimal" },
                responseMimeType = "application/json",
                responseJsonSchema = new { type = "object", properties, required = properties.Keys },
            },
        };
        var baseUrl = Environment.GetEnvironmentVariable("GEMINI_API_BASE_URL");
        var request = new HttpRequestMessage(
            HttpMethod.Post,
            $"{(string.IsNullOrEmpty(baseUrl) ? DefaultBaseUrl : baseUrl)}/v1beta/models/{Model}:generateContent")
        {
            Content = new StringContent(JsonSerializer.Serialize(body), Encoding.UTF8, "application/json"),
        };
        request.Headers.Add("x-goog-api-key", Environment.GetEnvironmentVariable("GEMINI_API_KEY"));
        return request;
    }

    private static async Task<HttpResponseMessage> Send(HttpRequestMessage request, CancellationToken deadline)
    {
        try
        {
            return await Client.SendAsync(request, HttpCompletionOption.ResponseHeadersRead, deadline);
        }
        catch (HttpRequestException error) when (error.HttpRequestError == HttpRequestError.InvalidResponse)
        {
            throw new Problem(502, $"Gemini {Model} sent a broken HTTP reply: {error.Message}");
        }
        catch (Exception error) when (error is HttpRequestException or OperationCanceledException)
        {
            throw new Problem(503, $"Gemini {Model} is unreachable: {error.Message}");
        }
    }

    private static (string Text, TokenUsage Usage) ParseReply(string replyText)
    {
        var reply = Parse<Reply>(replyText, ReplyJson);
        if (reply.Candidates is not [{ } candidate, ..])
        {
            throw InvalidPayload("no candidates");
        }
        if (candidate.FinishReason != "STOP")
        {
            throw new Problem(502, $"Gemini {Model} did not finish: {candidate.FinishReason}");
        }
        if (candidate.Content?.Parts is not [{ } part, ..])
        {
            throw InvalidPayload("no content");
        }
        return (part.Text, reply.UsageMetadata);
    }

    private static T Parse<T>(string json, JsonSerializerOptions options) where T : class
    {
        try
        {
            return JsonSerializer.Deserialize<T>(json, options) ?? throw InvalidPayload("null payload");
        }
        catch (JsonException error)
        {
            throw InvalidPayload(error.Message);
        }
    }

    private static JsonElement AsHailPayload(HailMessage hail) =>
        hail.Vessel is "" || hail.Message is ""
            ? throw InvalidPayload("hail_payload needs a vessel and a message")
            : JsonSerializer.SerializeToElement(hail, Wire.Json);

    private static Problem InvalidPayload(string cause) =>
        new(502, $"Gemini {Model} returned an invalid payload: {cause}");
}
