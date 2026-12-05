using System.Net;
using System.Text;
using System.Text.Json;
using ChuckNorrisVsTheWorld.Clients;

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
        handler = new StubHttpHandler(req =>
        {
            string json = JsonSerializer.Serialize(jsonResponder(req));
            return Task.FromResult(new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent(json, Encoding.UTF8, "application/json")
            });
        });
        return new GeminiClient(new HttpClient(handler) { BaseAddress = new Uri(GeminiClient.BaseUrl) }, "test-key");
    }
}
