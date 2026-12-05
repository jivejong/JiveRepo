using System.Net.Http.Json;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;
using ChuckNorrisVsTheWorld.Data;

namespace ChuckNorrisVsTheWorld.Clients;

public sealed class JokeSourceClient : IJokeSourceClient
{
    public const string BaseUrl = "https://api.chucknorris.io/";
    private readonly HttpClient _httpClient;
    private readonly Regex? _blockedRegex;

    public JokeSourceClient(HttpClient httpClient, ContentStore contentStore)
    {
        _httpClient = httpClient;
        var patterns = contentStore.LoadBlockedWords()
            .Where(w => !string.IsNullOrWhiteSpace(w))
            .Select(w => Regex.Escape(w.Trim()))
            .OrderByDescending(p => p.Length)
            .ToArray();

        _blockedRegex = patterns.Length > 0
            ? new Regex($@"\b(?:{string.Join('|', patterns)})\b", RegexOptions.IgnoreCase | RegexOptions.Compiled)
            : null;
    }

    public async Task<string?> FindUsableJokeAsync(string opponentName, CancellationToken cancellationToken = default)
    {
        if (string.IsNullOrWhiteSpace(opponentName)) return null;

        try
        {
            string query = Uri.EscapeDataString(opponentName.Trim());
            using var response = await _httpClient.GetAsync($"jokes/search?query={query}", cancellationToken);
            if (!response.IsSuccessStatusCode) return null;

            var payload = await response.Content.ReadFromJsonAsync<JokeSearchResponse>(cancellationToken: cancellationToken);
            if (payload?.Result is null) return null;

            return payload.Result
                .FirstOrDefault(IsUsable)
                ?.Value.Trim();
        }
        catch (HttpRequestException)
        {
            return null;
        }
        catch (JsonException)
        {
            return null;
        }
        catch (TaskCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            return null;
        }
    }

    private bool IsUsable(JokeItem item)
    {
        if (string.IsNullOrWhiteSpace(item.Value)) return false;
        if (item.Categories?.Any(c => c.Equals("explicit", StringComparison.OrdinalIgnoreCase)) == true) return false;
        return _blockedRegex is null || !_blockedRegex.IsMatch(item.Value);
    }

    private sealed record JokeSearchResponse([property: JsonPropertyName("result")] JokeItem[]? Result);
    private sealed record JokeItem(
        [property: JsonPropertyName("value")] string Value,
        [property: JsonPropertyName("categories")] string[]? Categories);
}
