using System.Net;
using System.Text;
using System.Text.Json;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;

namespace ChuckNorrisVsTheWorld.Tests;

internal sealed class StubHttpHandler(Func<HttpRequestMessage, Task<HttpResponseMessage>> responder) : HttpMessageHandler
{
    public int CallCount { get; private set; }

    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellationToken)
    {
        CallCount++;
        return responder(request);
    }

    public static GeminiClient CreateGeminiClient(Func<HttpRequestMessage, object> jsonResponder, out StubHttpHandler handler)
    {
        handler = new StubHttpHandler(req => Task.FromResult(JsonOk(jsonResponder(req))));
        return new GeminiClient(new HttpClient(handler) { BaseAddress = new Uri(GeminiClient.BaseUrl) }, "test-key");
    }

    public static JokeSourceClient CreateJokeSourceClient(Func<HttpRequestMessage, Task<HttpResponseMessage>> responder, ContentStore content) =>
        new(new HttpClient(new StubHttpHandler(responder)) { BaseAddress = new Uri(JokeSourceClient.BaseUrl) }, content);

    public static JokeSourceClient CreateEmptyJokeSourceClient(ContentStore content) =>
        CreateJokeSourceClient(_ => Task.FromResult(JsonOk(new { total = 0, result = Array.Empty<object>() })), content);

    public static HttpResponseMessage JsonOk(object payload) =>
        new(HttpStatusCode.OK) { Content = new StringContent(JsonSerializer.Serialize(payload), Encoding.UTF8, "application/json") };
}
