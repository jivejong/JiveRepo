using Bunit;
using Microsoft.AspNetCore.Components;
using Microsoft.Extensions.DependencyInjection;
using SuperHeroOps.Core;
using SuperHeroOps.Web.Components.Pages;

namespace SuperHeroOps.Integration.Tests;

[Collection("Postgres")]
public sealed class NeighborhoodAndHeroPagesTests(PostgresTestFixture fixture)
{
    [Fact]
    public async Task R011_Home_DisplaysAll77AreasAndTogglesSortOrder()
    {
        await fixture.ResetDataAsync(seedAreas: true);
        await using (var db = await fixture.DbFactory.CreateDbContextAsync())
        {
            db.CrimeIncidents.AddRange(
                new CrimeIncident { CaseNumber = "A1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 25, Arrest = true },
                new CrimeIncident { CaseNumber = "A2", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 25, Arrest = false },
                new CrimeIncident { CaseNumber = "G1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "BATTERY", CommunityAreaId = 56, Arrest = true });
            await db.SaveChangesAsync();
        }

        using var ctx = new BunitContext();
        ctx.Services.AddSingleton(fixture.DbFactory);
        var cut = ctx.Render<Home>();

        cut.WaitForAssertion(() => Assert.Equal(77, cut.FindAll("tbody tr").Count));
        var rows = cut.FindAll("tbody tr");
        Assert.Contains("Austin", rows[0].TextContent);
        Assert.Contains("Garfield Ridge", rows[1].TextContent);
        Assert.Contains("0.0%", rows[2].TextContent);

        await cut.InvokeAsync(() => cut.FindAll("thead th")[0].Click());
        cut.WaitForAssertion(() => Assert.Contains("Woodlawn", cut.FindAll("tbody tr")[0].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[0].Click());
        cut.WaitForAssertion(() => Assert.Contains("Albany Park", cut.FindAll("tbody tr")[0].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[1].Click());
        cut.WaitForAssertion(() => Assert.Contains("Austin", cut.FindAll("tbody tr")[0].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[1].Click());
        cut.WaitForAssertion(() => Assert.Equal("0", cut.FindAll("tbody tr")[0].QuerySelectorAll("td")[1].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[2].Click());
        cut.WaitForAssertion(() => Assert.Equal("1", cut.FindAll("tbody tr")[0].QuerySelectorAll("td")[2].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[2].Click());
        cut.WaitForAssertion(() => Assert.Equal("0", cut.FindAll("tbody tr")[0].QuerySelectorAll("td")[2].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[3].Click());
        cut.WaitForAssertion(() => Assert.Contains("100.0%", cut.FindAll("tbody tr")[0].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[3].Click());
        cut.WaitForAssertion(() => Assert.Contains("0.0%", cut.FindAll("tbody tr")[0].TextContent));
    }

    [Fact]
    public async Task R012_NeighborhoodDetail_DisplaysBreakdownLinkAndNotFound()
    {
        await fixture.ResetDataAsync(seedAreas: true);
        await using (var db = await fixture.DbFactory.CreateDbContextAsync())
        {
            db.CrimeIncidents.AddRange(
                new CrimeIncident { CaseNumber = "G1", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56, Arrest = false },
                new CrimeIncident { CaseNumber = "G2", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "THEFT", CommunityAreaId = 56, Arrest = true },
                new CrimeIncident { CaseNumber = "G3", OccurredAt = PostgresTestFixture.SampleOccurredAt, PrimaryType = "BATTERY", CommunityAreaId = 56, Arrest = false });
            await db.SaveChangesAsync();
        }

        using var ctx = new BunitContext();
        ctx.Services.AddSingleton(fixture.DbFactory);

        var valid = ctx.Render<NeighborhoodDetail>(p => p.Add(x => x.Id, 56));
        valid.WaitForAssertion(() => Assert.Contains("Garfield Ridge", valid.Markup));
        Assert.Contains("<strong>3</strong> incidents, <strong>1</strong> arrests", valid.Markup);
        Assert.Contains("33.3% arrest rate", valid.Markup);
        Assert.Contains("href=\"heroes/56\"", valid.Markup);
        var rows = valid.FindAll("tbody tr");
        Assert.Equal(2, rows.Count);
        Assert.Contains("THEFT", rows[0].TextContent);
        Assert.Equal("2", rows[0].QuerySelectorAll("td")[1].TextContent);
        Assert.Contains("BATTERY", rows[1].TextContent);
        Assert.Equal("1", rows[1].QuerySelectorAll("td")[1].TextContent);

        var missing = ctx.Render<NeighborhoodDetail>(p => p.Add(x => x.Id, 999));
        missing.WaitForAssertion(() => Assert.Contains("No community area found for id 999", missing.Markup));
    }

    [Fact]
    public async Task R013_HeroRoster_SupportsAutocompleteSearchAndCrossPageChecklist()
    {
        var heroes = Enumerable.Range(1, 34)
            .Select(i => PostgresTestFixture.MakeHero(i, $"Hero {i:D2}"))
            .Append(PostgresTestFixture.MakeHero(70, "Batman", fullName: "Bruce Wayne"))
            .ToArray();
        await fixture.ResetDataAsync(seedAreas: true, heroes);

        using var ctx = new BunitContext();
        ctx.Services.AddSingleton(fixture.DbFactory);
        var nav = ctx.Services.GetRequiredService<NavigationManager>();
        var cut = ctx.Render<HeroRoster>(p => p.Add(x => x.AreaId, 56));

        cut.WaitForAssertion(() => Assert.NotNull(cut.Find("#hero-search")));
        cut.Find("#hero-search").Input("Bat");
        Assert.Contains("Batman", cut.Find("#hero-suggestions").TextContent);

        cut.Find("form.hero-search-form").Submit();
        Assert.EndsWith("/heroes/56/results?q=Bat", nav.Uri);

        cut.Find("button[aria-pressed='false']").Click();
        cut.Find("button[aria-pressed='true']").Click();
        Assert.Empty(cut.FindAll(".hero-roster-browser"));
        cut.Find("button[aria-pressed='false']").Click();
        Assert.NotNull(cut.Find("#hero-search"));
        cut.Find("button[aria-label='Add Batman to deployment']").Click();
        cut.Find("button[aria-label='Add Hero 01 to deployment']").Click();
        cut.Find("button[aria-label='Add Hero 02 to deployment']").Click();
        cut.FindAll(".hero-roster-pagination button")[1].Click();
        cut.Find("button[aria-label='Add Hero 30 to deployment']").Click();

        Assert.Contains("Deployment Cart (4 / 4)", cut.Markup);
        Assert.Contains("Maximum of 4 superheroes reached.", cut.Markup);
        Assert.True(cut.Find("button[aria-label='Add Hero 31 to deployment']").HasAttribute("disabled"));

        cut.Find("button[aria-label='Remove Hero 01']").Click();
        Assert.Contains("Deployment Cart (3 / 4)", cut.Markup);
        cut.Find("button[aria-label='Add Hero 31 to deployment']").Click();
        cut.Find(".deployment-cart-actions button.btn-success").Click();
        Assert.EndsWith("/deploy/56/details?heroIds=2&heroIds=30&heroIds=31&heroIds=70", nav.Uri);

        await cut.InvokeAsync(() => cut.Find(".deployment-cart-actions button.btn-outline-secondary").Click());
        cut.WaitForAssertion(() => Assert.Contains("Deployment Cart (0 / 4)", cut.Markup));
        Assert.True(cut.Find(".deployment-cart-actions button.btn-success").HasAttribute("disabled"));

        using var suggestionCtx = new BunitContext();
        suggestionCtx.Services.AddSingleton(fixture.DbFactory);
        var suggestionNav = suggestionCtx.Services.GetRequiredService<NavigationManager>();
        suggestionNav.NavigateTo("/heroes/56?heroIds=1");
        var suggestionCut = suggestionCtx.Render<HeroRoster>(p => p.Add(x => x.AreaId, 56));
        suggestionCut.WaitForAssertion(() => Assert.NotNull(suggestionCut.Find("#hero-search")));
        suggestionCut.Find("#hero-search").Input("Bat");
        await suggestionCut.InvokeAsync(() => suggestionCut.Find(".hero-autocomplete-option").Click());
        Assert.EndsWith("/heroes/56/results?q=Batman&heroIds=1", suggestionNav.Uri);
    }

    [Fact]
    public async Task R014_HeroSearchResults_HandlesBlankNoMatchAndDeploy()
    {
        await fixture.ResetDataAsync(
            seedAreas: true,
            PostgresTestFixture.MakeHero(70, "Batman"),
            PostgresTestFixture.MakeHero(71, "Batgirl"),
            PostgresTestFixture.MakeHero(100, "Wonder Woman"));

        using (var blankCtx = new BunitContext())
        {
            blankCtx.Services.AddSingleton(fixture.DbFactory);
            blankCtx.Services.GetRequiredService<NavigationManager>().NavigateTo("/heroes/56/results");
            var blank = blankCtx.Render<HeroSearchResults>(p => p.Add(x => x.AreaId, 56));
            blank.WaitForAssertion(() => Assert.Contains("Enter a hero search", blank.Markup));
        }

        using (var noMatchCtx = new BunitContext())
        {
            noMatchCtx.Services.AddSingleton(fixture.DbFactory);
            noMatchCtx.Services.GetRequiredService<NavigationManager>().NavigateTo("/heroes/56/results?q=NoMatchXYZ");
            var noMatch = noMatchCtx.Render<HeroSearchResults>(p => p.Add(x => x.AreaId, 56));
            noMatch.WaitForAssertion(() => Assert.Contains("No heroes found for", noMatch.Markup));
        }

        using var matchCtx = new BunitContext();
        matchCtx.Services.AddSingleton(fixture.DbFactory);
        var nav = matchCtx.Services.GetRequiredService<NavigationManager>();
        nav.NavigateTo("/heroes/56/results?q=Bat&heroIds=100");
        var match = matchCtx.Render<HeroSearchResults>(p => p.Add(x => x.AreaId, 56));
        match.WaitForAssertion(() => Assert.Equal(2, match.FindAll("tbody tr").Count));
        Assert.Contains("Deployment Cart (1 / 4)", match.Markup);
        Assert.Contains("Wonder Woman", match.Find(".deployment-cart").TextContent);

        match.Find("button[aria-label='Add Batgirl to deployment']").Click();
        match.WaitForAssertion(() => Assert.Contains("Deployment Cart (2 / 4)", match.Markup));
        Assert.Contains("heroes/56?heroIds=71&amp;heroIds=100", match.Markup);

        match.Find(".deployment-cart-actions button.btn-success").Click();
        Assert.EndsWith("/deploy/56/details?heroIds=71&heroIds=100", nav.Uri);
    }

    [Fact]
    public async Task R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare()
    {
        var hero = PostgresTestFixture.MakeHero(70, "Batman", fullName: "Bruce Wayne");
        var others = Enumerable.Range(1, 4).Select(i => PostgresTestFixture.MakeHero(i, $"Hero {i}"));
        await fixture.ResetDataAsync(seedAreas: true, [hero, .. others]);

        using (var cappedCtx = new BunitContext())
        {
            cappedCtx.Services.AddSingleton(fixture.DbFactory);
            cappedCtx.Services.GetRequiredService<NavigationManager>()
                .NavigateTo("/deploy/56/details?heroIds=1&heroIds=2&heroIds=3&heroIds=4&heroIds=70");
            var capped = cappedCtx.Render<DeployDetails>(p => p.Add(x => x.AreaId, 56));
            capped.WaitForAssertion(() => Assert.Equal(4, capped.FindAll(".hero-card-grid-4 .card").Count));
        }

        using var ctx = new BunitContext();
        ctx.Services.AddSingleton(fixture.DbFactory);
        var nav = ctx.Services.GetRequiredService<NavigationManager>();
        nav.NavigateTo("/deploy/56/details?heroIds=70");
        var cut = ctx.Render<DeployDetails>(p => p.Add(x => x.AreaId, 56));

        cut.WaitForAssertion(() => Assert.Equal(13, cut.FindAll("dt").Count));
        Assert.NotNull(cut.Find(".hero-card-grid-1"));
        Assert.Contains("Bruce Wayne", cut.Markup);
        Assert.Contains("—", cut.Markup);

        await cut.InvokeAsync(() => cut.Find("button.btn-success").Click());
        cut.WaitForAssertion(() => Assert.EndsWith("/deploy/56/compare?heroIds=70", nav.Uri));
    }
}
