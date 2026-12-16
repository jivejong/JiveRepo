using System.Net;
using System.Text;
using System.Text.Json;
using Bunit;
using Microsoft.AspNetCore.Components;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using SuperHeroOps.Core;
using SuperHeroOps.Core.Reports;
using SuperHeroOps.Web.Components.Pages;
using SuperHeroOps.Web.Services;

namespace SuperHeroOps.Integration.Tests;

[Collection("Postgres")]
public sealed class DeployAndShellTests(PostgresTestFixture fixture)
{
    private static GeminiHeroReportService CreateGeminiService(HttpMessageHandler handler)
        => new(new HttpClient(handler), new CapturingLogger<GeminiHeroReportService>());

    private static string ValidGeminiPayload() => JsonSerializer.Serialize(new
    {
        choices = new[]
        {
            new
            {
                message = new
                {
                    role = "assistant",
                    content = """{"risk_assessment":"Elevated theft.","predicted_impact_narrative":"Reduced property crime.","recommendation":"Deploy nightly."}""",
                },
            },
        },
    });

    [Fact]
    public async Task R016_DeployCompare_RendersBannerPersistsScoresOnceAndEnforcesUniqueIndex()
    {
        await fixture.ResetDataAsync(
            seedAreas: true,
            PostgresTestFixture.MakeHero(70, "Batman", intelligence: 100, speed: 50),
            PostgresTestFixture.MakeHero(1, "A-Bomb", intelligence: 50, speed: 50));

        await using (var db = await fixture.DbFactory.CreateDbContextAsync())
        {
            db.CrimeIncidents.Add(new CrimeIncident
            {
                CaseNumber = "T1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56,
            });
            await db.SaveChangesAsync();
        }

        using var ctx = new BunitContext();
        ctx.Services.AddSingleton(fixture.DbFactory);
        ctx.Services.GetRequiredService<NavigationManager>().NavigateTo("/deploy/56/compare?heroIds=70&heroIds=1");
        var cut = ctx.Render<DeployCompare>(p => p.Add(x => x.AreaId, 56));

        cut.WaitForAssertion(() => Assert.Contains("Simulated Intervention Model", cut.Markup));
        Assert.Contains("40.0% projected effect", cut.Markup);

        var persistedCount = 0;
        for (var i = 0; i < 40; i++)
        {
            await using var checkDb = await fixture.DbFactory.CreateDbContextAsync();
            persistedCount = await checkDb.InterventionScores.CountAsync();
            if (persistedCount == 2)
            {
                break;
            }

            await Task.Delay(50);
        }

        Assert.Equal(2, persistedCount);
        await using var verifyDb = await fixture.DbFactory.CreateDbContextAsync();

        verifyDb.InterventionScores.Add(new InterventionScore
        {
            CommunityAreaId = 56, HeroId = 70, CrimeCategory = "Property", NormalizedScore = 100, ProjectedEffectPercent = 40, ComputedAt = DateTime.UtcNow,
        });
        await Assert.ThrowsAsync<DbUpdateException>(() => verifyDb.SaveChangesAsync());

        await using (var unscoredDb = await fixture.DbFactory.CreateDbContextAsync())
        {
            unscoredDb.CrimeIncidents.Add(new CrimeIncident
            {
                CaseNumber = "U1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "OTHER OFFENSE", CommunityAreaId = 1,
            });
            await unscoredDb.SaveChangesAsync();
        }

        using var unscoredCtx = new BunitContext();
        unscoredCtx.Services.AddSingleton(fixture.DbFactory);
        unscoredCtx.Services.GetRequiredService<NavigationManager>().NavigateTo("/deploy/1/compare?heroIds=70");
        var unscored = unscoredCtx.Render<DeployCompare>(p => p.Add(x => x.AreaId, 1));
        unscored.WaitForAssertion(() => Assert.Contains("No scoreable crime categories", unscored.Markup));
        Assert.Contains("Simulated Intervention Model", unscored.Markup);
        Assert.Empty(unscored.FindAll("table"));
        await using var unscoredVerifyDb = await fixture.DbFactory.CreateDbContextAsync();
        Assert.Equal(0, await unscoredVerifyDb.InterventionScores.CountAsync(s => s.CommunityAreaId == 1));
    }

    [Fact]
    public async Task R017_DeployReports_CapsAt4DynamicGridAutoGeneratesAndRecallsCache()
    {
        var heroes = Enumerable.Range(1, 5).Select(i => PostgresTestFixture.MakeHero(i, $"Hero {i}")).ToArray();
        await fixture.ResetDataAsync(seedAreas: true, heroes);
        await using (var db = await fixture.DbFactory.CreateDbContextAsync())
        {
            db.CrimeIncidents.Add(new CrimeIncident
            {
                CaseNumber = "T1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56,
            });
            await db.SaveChangesAsync();
        }

        var prevKey = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        try
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", "test-key");
            var handler = new StubHttpMessageHandler((_, _) => new HttpResponseMessage(HttpStatusCode.OK)
            {
                Content = new StringContent(ValidGeminiPayload(), Encoding.UTF8, "application/json"),
            });

            using (var cappedCtx = new BunitContext())
            {
                cappedCtx.Services.AddSingleton(fixture.DbFactory);
                cappedCtx.Services.AddSingleton(CreateGeminiService(handler));
                cappedCtx.Services.GetRequiredService<NavigationManager>()
                    .NavigateTo("/deploy/56/reports?heroIds=1&heroIds=2&heroIds=3&heroIds=4&heroIds=5");
                var capped = cappedCtx.Render<DeployReports>(p => p.Add(x => x.AreaId, 56));
                capped.WaitForAssertion(() => Assert.Contains("Hero reports generated.", capped.Markup));
                Assert.Equal(4, capped.FindAll(".card").Count);
                Assert.NotNull(capped.Find(".hero-card-grid-4"));
                Assert.Contains("Selection capped at 4 heroes", capped.Markup);
                Assert.Contains(HeroReportDisclaimer.Text, capped.Markup);
                Assert.Empty(capped.FindAll("button"));
                var startNewLink = capped.Find("a.btn.btn-primary");
                Assert.Equal("/", startNewLink.GetAttribute("href"));
                Assert.Contains("Start New Analysis", startNewLink.TextContent);
                Assert.Equal(4, handler.CallCount);
            }

            await using (var verifyCappedDb = await fixture.DbFactory.CreateDbContextAsync())
            {
                Assert.Equal(4, await verifyCappedDb.InterventionScores.CountAsync());
                Assert.Equal(4, await verifyCappedDb.HeroReports.CountAsync());
            }

            var cachedCallCountBefore = handler.CallCount;
            foreach (var (count, query) in new[]
            {
                (1, "heroIds=1"),
                (2, "heroIds=1&heroIds=2"),
                (3, "heroIds=1&heroIds=2&heroIds=3"),
            })
            {
                using var cachedCtx = new BunitContext();
                cachedCtx.Services.AddSingleton(fixture.DbFactory);
                cachedCtx.Services.AddSingleton(CreateGeminiService(handler));
                cachedCtx.Services.GetRequiredService<NavigationManager>().NavigateTo($"/deploy/56/reports?{query}");
                var cached = cachedCtx.Render<DeployReports>(p => p.Add(x => x.AreaId, 56));
                cached.WaitForAssertion(() => Assert.Contains("Showing cached hero reports.", cached.Markup));
                Assert.NotNull(cached.Find($".hero-card-grid-{count}"));
                Assert.Empty(cached.FindAll("button"));
                Assert.Equal(cachedCallCountBefore, handler.CallCount);
            }

            await using var verifyDb = await fixture.DbFactory.CreateDbContextAsync();
            verifyDb.HeroReports.Add(new HeroReport
            {
                CommunityAreaId = 56, HeroId = 1, RiskAssessment = "dup", PredictedImpactNarrative = "dup", Recommendation = "dup", GeneratedAt = DateTime.UtcNow,
            });
            await Assert.ThrowsAsync<DbUpdateException>(() => verifyDb.SaveChangesAsync());
        }
        finally
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", prevKey);
        }
    }

    [Fact]
    public async Task R018_DeployReports_DisplaysMissingKeyErrorWithZeroGeminiCalls()
    {
        await fixture.ResetDataAsync(seedAreas: true, PostgresTestFixture.MakeHero(1, "A-Bomb"));
        var prevKey = Environment.GetEnvironmentVariable("GEMINI_API_KEY");
        try
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", null);
            var handler = new StubHttpMessageHandler((_, _) => new HttpResponseMessage(HttpStatusCode.OK));
            using var ctx = new BunitContext();
            ctx.Services.AddSingleton(fixture.DbFactory);
            ctx.Services.AddSingleton(CreateGeminiService(handler));
            ctx.Services.GetRequiredService<NavigationManager>().NavigateTo("/deploy/56/reports?heroIds=1");

            var cut = ctx.Render<DeployReports>(p => p.Add(x => x.AreaId, 56));
            cut.WaitForAssertion(() => Assert.Contains("GEMINI_API_KEY is not set", cut.Markup));
            Assert.Empty(cut.FindAll("button.btn-success"));
            Assert.Equal(0, handler.CallCount);
        }
        finally
        {
            Environment.SetEnvironmentVariable("GEMINI_API_KEY", prevKey);
        }
    }

    [Fact]
    public async Task R020_WebShell_RendersBannerDisclaimerNavWithoutAboutAndRoutesNotFound()
    {
        var prevConn = Environment.GetEnvironmentVariable("SUPERHEROOPS_DB_CONNECTION");
        try
        {
            Environment.SetEnvironmentVariable("SUPERHEROOPS_DB_CONNECTION", PostgresTestFixture.ConnectionString);
            await using var factory = new WebApplicationFactory<Program>();
            using var client = factory.CreateClient(new WebApplicationFactoryClientOptions
            {
                BaseAddress = new Uri("https://localhost"),
            });

            var homeHtml = await client.GetStringAsync("/");
            Assert.Contains("app-title-banner", homeHtml);
            Assert.Contains("alt=\"SuperHeroOps\"", homeHtml);
            Assert.Contains("How it works:", homeHtml);
            Assert.Contains("Neighborhoods", homeHtml);
            Assert.DoesNotContain("learn.microsoft.com", homeHtml, StringComparison.OrdinalIgnoreCase);

            var notFoundResponse = await client.GetAsync("/nonexistent-route-xyz");
            Assert.Equal(HttpStatusCode.NotFound, notFoundResponse.StatusCode);
            var notFoundHtml = await notFoundResponse.Content.ReadAsStringAsync();
            Assert.Contains("Not Found", notFoundHtml);
        }
        finally
        {
            Environment.SetEnvironmentVariable("SUPERHEROOPS_DB_CONNECTION", prevConn);
        }
    }
}
