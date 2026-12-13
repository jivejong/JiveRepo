using System.Net;
using System.Text;
using System.Text.Json;
using SuperHeroOps.Core;
using SuperHeroOps.Core.Reports;
using SuperHeroOps.Web.Services;

namespace SuperHeroOps.Integration.Tests;

[Collection("Postgres")]
public sealed class GeminiHeroReportServiceTests
{
    private static readonly CrimeSummary SampleSummary = new("Garfield Ridge", 100, 12, [("THEFT", 40)]);
    private static readonly Hero SampleHero = PostgresTestFixture.MakeHero(70, "Batman");
    private static readonly IReadOnlyList<InterventionScore> SampleScores =
    [
        new InterventionScore { CommunityAreaId = 56, HeroId = 70, CrimeCategory = "Property", NormalizedScore = 100, ProjectedEffectPercent = 40 },
    ];

    private static string WrapGeminiJson(string content) =>
        JsonSerializer.Serialize(new
        {
            choices = new[] { new { message = new { role = "assistant", content } } },
        });

    [Fact]
    public async Task R017_GeminiService_EnforcesTimeoutDisclaimerSanitizedLoggingAnd2xxJsonRetry()
    {
        var previousKey = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        const string secretKey = "test-secret-key-999";
        try
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", secretKey);

            var retryHandler = new StubHttpMessageHandler((_, attempt) =>
            {
                var body = attempt == 1
                    ? WrapGeminiJson("not-json")
                    : WrapGeminiJson("""{"risk_assessment":"High theft.","predicted_impact_narrative":"Projected drop.","recommendation":"Deploy."}""");
                return new HttpResponseMessage(HttpStatusCode.OK)
                {
                    Content = new StringContent(body, Encoding.UTF8, "application/json"),
                };
            });
            using var retryHttp = new HttpClient(retryHandler);
            var retryLogger = new CapturingLogger<GeminiHeroReportService>();
            var retryService = new GeminiHeroReportService(retryHttp, retryLogger);
            Assert.Equal(TimeSpan.FromSeconds(30), retryHttp.Timeout);

            var content = await retryService.GenerateAsync(SampleHero, SampleSummary, SampleScores);
            Assert.NotNull(content);
            Assert.Equal(2, retryHandler.CallCount);
            Assert.EndsWith(HeroReportDisclaimer.Text, content!.PredictedImpactNarrative);
            Assert.DoesNotContain(retryLogger.Messages, m => m.Contains(secretKey, StringComparison.Ordinal));

            foreach (var status in new[] { HttpStatusCode.Unauthorized, HttpStatusCode.Forbidden, HttpStatusCode.NotFound })
            {
                var errHandler = new StubHttpMessageHandler((_, _) => new HttpResponseMessage(status));
                using var errHttp = new HttpClient(errHandler);
                var errLogger = new CapturingLogger<GeminiHeroReportService>();
                var errService = new GeminiHeroReportService(errHttp, errLogger);

                Assert.Null(await errService.GenerateAsync(SampleHero, SampleSummary, SampleScores));
                Assert.Equal(1, errHandler.CallCount);
                Assert.Contains(errLogger.Messages, m => m.Contains(((int)status).ToString()));
                Assert.DoesNotContain(errLogger.Messages, m => m.Contains(secretKey, StringComparison.Ordinal));
            }

            var timeoutHandler = new StubHttpMessageHandler((_, _) => throw new TaskCanceledException("timeout"));
            using var timeoutHttp = new HttpClient(timeoutHandler);
            var timeoutLogger = new CapturingLogger<GeminiHeroReportService>();
            var timeoutService = new GeminiHeroReportService(timeoutHttp, timeoutLogger);
            Assert.Null(await timeoutService.GenerateAsync(SampleHero, SampleSummary, SampleScores));
            Assert.Equal(1, timeoutHandler.CallCount);
            Assert.Single(timeoutLogger.Messages);
        }
        finally
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", previousKey);
        }
    }

    [Fact]
    public async Task R018_GeminiService_ShortCircuitsWhenApiKeyUnset()
    {
        var previousKey = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        try
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", null);
            var handler = new StubHttpMessageHandler((_, _) => new HttpResponseMessage(HttpStatusCode.OK));
            using var http = new HttpClient(handler);
            var logger = new CapturingLogger<GeminiHeroReportService>();
            var service = new GeminiHeroReportService(http, logger);

            var result = await service.GenerateAsync(SampleHero, SampleSummary, SampleScores);
            Assert.Null(result);
            Assert.Equal(0, handler.CallCount);
            Assert.Single(logger.Messages);
        }
        finally
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", previousKey);
        }
    }
}
