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
        await cut.InvokeAsync(() => cut.FindAll("thead th")[2].Click());
        cut.WaitForAssertion(() => Assert.Equal("1", cut.FindAll("tbody tr")[0].QuerySelectorAll("td")[2].TextContent));
        await cut.InvokeAsync(() => cut.FindAll("thead th")[3].Click());
        cut.WaitForAssertion(() => Assert.Contains("100.0%", cut.FindAll("tbody tr")[0].TextContent));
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
        Assert.Contains("href=\"heroes/56\"", valid.Markup);
        var rows = valid.FindAll("tbody tr");
        Assert.Equal(2, rows.Count);
        Assert.Contains("THEFT", rows[0].TextContent);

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

        cut.FindAll(".hero-selection-modes button")[1].Click();
        cut.FindAll("tbody input[type='checkbox']")[0].Change(true);
        cut.FindAll(".hero-roster-pagination button")[1].Click();
        cut.FindAll("tbody input[type='checkbox']")[0].Change(true);
        cut.Find(".hero-results-actions button.btn-success").Click();
        Assert.EndsWith("/deploy/56/details?heroIds=30&heroIds=70", nav.Uri);

        using var suggestionCtx = new BunitContext();
        suggestionCtx.Services.AddSingleton(fixture.DbFactory);
        var suggestionNav = suggestionCtx.Services.GetRequiredService<NavigationManager>();
        var suggestionCut = suggestionCtx.Render<HeroRoster>(p => p.Add(x => x.AreaId, 56));
        suggestionCut.WaitForAssertion(() => Assert.NotNull(suggestionCut.Find("#hero-search")));
        suggestionCut.Find("#hero-search").Input("Bat");
        await suggestionCut.InvokeAsync(() => suggestionCut.Find(".hero-autocomplete-option").Click());
        Assert.EndsWith("/heroes/56/results?q=Batman", suggestionNav.Uri);
    }

    [Fact]
    public async Task R014_HeroSearchResults_HandlesBlankNoMatchAndDeploy()
    {
        await fixture.ResetDataAsync(
            seedAreas: true,
            PostgresTestFixture.MakeHero(70, "Batman"),
            PostgresTestFixture.MakeHero(71, "Batgirl"));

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
        nav.NavigateTo("/heroes/56/results?q=Bat");
        var match = matchCtx.Render<HeroSearchResults>(p => p.Add(x => x.AreaId, 56));
        match.WaitForAssertion(() => Assert.Equal(2, match.FindAll("tbody tr").Count));
        match.FindAll("tbody input[type='checkbox']")[0].Change(true);
        match.WaitForAssertion(() => Assert.False(match.Find(".hero-results-actions button.btn-success").HasAttribute("disabled")));
        match.Find(".hero-results-actions button.btn-success").Click();
        Assert.EndsWith("/deploy/56/details?heroIds=71", nav.Uri);
    }

    [Fact]
    public async Task R015_DeployDetails_Displays13BioFieldsAndNavigatesToCompare()
    {
        var hero = PostgresTestFixture.MakeHero(70, "Batman", fullName: "Bruce Wayne");
        await fixture.ResetDataAsync(seedAreas: true, hero);

        using var ctx = new BunitContext();
        ctx.Services.AddSingleton(fixture.DbFactory);
        var nav = ctx.Services.GetRequiredService<NavigationManager>();
        nav.NavigateTo("/deploy/56/details?heroIds=70");
        var cut = ctx.Render<DeployDetails>(p => p.Add(x => x.AreaId, 56));

        cut.WaitForAssertion(() => Assert.Equal(13, cut.FindAll("dt").Count));
        Assert.Contains("Bruce Wayne", cut.Markup);
        Assert.Contains("—", cut.Markup);

        await cut.InvokeAsync(() => cut.Find("button.btn-success").Click());
        cut.WaitForAssertion(() => Assert.EndsWith("/deploy/56/compare?heroIds=70", nav.Uri));
    }
}
