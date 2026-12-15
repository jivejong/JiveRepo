using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Data;

namespace SuperHeroOps.Web.Services;

public sealed record CrimeTypeTotals(string PrimaryType, int Count, int Arrests);

public static class CrimeStats
{
    // Sorted before the projection: EF cannot translate an ordering on a record's constructor arguments.
    public static Task<List<CrimeTypeTotals>> LoadTypeTotalsAsync(SuperHeroOpsDbContext db, int areaId)
        => db.CrimeIncidents
            .Where(c => c.CommunityAreaId == areaId)
            .GroupBy(c => c.PrimaryType)
            .OrderByDescending(g => g.Count())
            .Select(g => new CrimeTypeTotals(g.Key, g.Count(), g.Count(c => c.Arrest)))
            .ToListAsync();

    public static double ArrestRatePercent(int arrests, int incidents)
        => incidents == 0 ? 0 : 100.0 * arrests / incidents;
}
