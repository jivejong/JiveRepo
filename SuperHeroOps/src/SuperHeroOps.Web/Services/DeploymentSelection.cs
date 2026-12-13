using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Core;
using SuperHeroOps.Data;

namespace SuperHeroOps.Web.Services;

public static class DeploymentSelection
{
    public static string BuildHeroIdsQuery(IEnumerable<int>? heroIds) =>
        string.Join("&", (heroIds ?? []).Select(id => $"heroIds={id}"));

    public static async Task<(CommunityArea? Area, List<Hero> Heroes)> LoadAsync(
        SuperHeroOpsDbContext db, int areaId, int[]? heroIds)
    {
        var area = await db.CommunityAreas.FirstOrDefaultAsync(a => a.Id == areaId);
        if (area is null)
        {
            return (null, []);
        }

        var ids = heroIds ?? [];
        var heroes = await db.Heroes.Where(h => ids.Contains(h.Id)).OrderBy(h => h.Name).ToListAsync();
        return (area, heroes);
    }
}
