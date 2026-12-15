using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Core;
using SuperHeroOps.Data;

namespace SuperHeroOps.Web.Services;

public static class DeploymentSelection
{
    public const int MaxHeroes = 4;

    public static int[] NormalizeHeroIds(IEnumerable<int>? heroIds) =>
        (heroIds ?? []).Distinct().Take(MaxHeroes).ToArray();

    public static bool IsCapped(IEnumerable<int>? heroIds) =>
        (heroIds ?? []).Distinct().Count() > MaxHeroes;

    public static string BuildHeroIdsQuery(IEnumerable<int>? heroIds) =>
        string.Join("&", NormalizeHeroIds(heroIds).OrderBy(id => id).Select(id => $"heroIds={id}"));

    public static string BuildHeroSearchUrl(int areaId, IEnumerable<int>? heroIds, string? query = null)
    {
        List<string> queryParts = [];
        if (!string.IsNullOrWhiteSpace(query))
        {
            queryParts.Add($"q={Uri.EscapeDataString(query.Trim())}");
        }

        var heroQuery = BuildHeroIdsQuery(heroIds);
        if (heroQuery.Length > 0)
        {
            queryParts.Add(heroQuery);
        }

        return queryParts.Count == 0
            ? $"heroes/{areaId}"
            : $"heroes/{areaId}?{string.Join("&", queryParts)}";
    }

    public static string BuildHeroResultsUrl(int areaId, string query, IEnumerable<int>? heroIds)
    {
        var url = $"heroes/{areaId}/results?q={Uri.EscapeDataString(query.Trim())}";
        var heroQuery = BuildHeroIdsQuery(heroIds);
        return heroQuery.Length == 0 ? url : $"{url}&{heroQuery}";
    }

    // Case-insensitive substring match across the fields R-013 names for hero search.
    public static bool MatchesQuery(Hero hero, string query)
    {
        var value = query.Trim();
        return ContainsIgnoringCase(hero.Name, value)
            || ContainsIgnoringCase(hero.FullName, value)
            || ContainsIgnoringCase(hero.Aliases, value)
            || ContainsIgnoringCase(hero.Publisher, value);
    }

    private static bool ContainsIgnoringCase(string? value, string query) =>
        !string.IsNullOrWhiteSpace(value)
        && value.Contains(query, StringComparison.OrdinalIgnoreCase);

    public static string BuildDeployStepUrl(int areaId, string step, IEnumerable<int>? heroIds) =>
        $"deploy/{areaId}/{step}?{BuildHeroIdsQuery(heroIds)}";

    public static async Task<(CommunityArea? Area, List<Hero> Heroes)> LoadAsync(
        SuperHeroOpsDbContext db, int areaId, int[]? heroIds)
    {
        var area = await db.CommunityAreas.FirstOrDefaultAsync(a => a.Id == areaId);
        if (area is null)
        {
            return (null, []);
        }

        var ids = NormalizeHeroIds(heroIds);
        var heroes = await db.Heroes.Where(h => ids.Contains(h.Id)).OrderBy(h => h.Name).ToListAsync();
        return (area, heroes);
    }
}
