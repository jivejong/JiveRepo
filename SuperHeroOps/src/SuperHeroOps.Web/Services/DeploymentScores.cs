using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Core;
using SuperHeroOps.Core.Scoring;
using SuperHeroOps.Data;

namespace SuperHeroOps.Web.Services;

public sealed record ComputedDeploymentScores(
    List<(CrimeCategory Category, int IncidentCount)> CategoriesPresent,
    Dictionary<(int HeroId, CrimeCategory Category), double> EffectByHeroAndCategory,
    List<InterventionScore> Scores);

public static class DeploymentScores
{
    public static async Task<ComputedDeploymentScores> ComputeAsync(
        SuperHeroOpsDbContext db, int areaId, IReadOnlyList<Hero> selectedHeroes)
    {
        var rawTypeCounts = await db.CrimeIncidents
            .Where(c => c.CommunityAreaId == areaId)
            .GroupBy(c => c.PrimaryType)
            .Select(g => new { PrimaryType = g.Key, Count = g.Count() })
            .ToListAsync();

        var categoriesPresent = rawTypeCounts
            .Select(t => (Category: CrimeTypeCategorizer.Categorize(t.PrimaryType), t.Count))
            .Where(t => t.Category is not null)
            .GroupBy(t => t.Category!.Value)
            .Select(g => (Category: g.Key, IncidentCount: g.Sum(x => x.Count)))
            .OrderByDescending(cp => cp.IncidentCount)
            .ToList();

        var fullRoster = await db.Heroes.AsNoTracking().ToListAsync();
        var now = DateTime.UtcNow;
        var effectByHeroAndCategory = new Dictionary<(int HeroId, CrimeCategory Category), double>();
        var scores = new List<InterventionScore>();

        foreach (var (category, _) in categoriesPresent)
        {
            var normalized = InterventionScoring.NormalizeRoster(fullRoster, category);
            var label = category.ToLabel();

            foreach (var hero in selectedHeroes)
            {
                var score = normalized.GetValueOrDefault(hero.Id);
                var effect = InterventionScoring.ProjectedEffectPercent(score);
                effectByHeroAndCategory[(hero.Id, category)] = effect;
                scores.Add(new InterventionScore
                {
                    CommunityAreaId = areaId,
                    HeroId = hero.Id,
                    CrimeCategory = label,
                    NormalizedScore = score,
                    ProjectedEffectPercent = effect,
                    ComputedAt = now,
                });
            }
        }

        return new ComputedDeploymentScores(categoriesPresent, effectByHeroAndCategory, scores);
    }

    public static async Task UpsertAsync(
        SuperHeroOpsDbContext db, int areaId, IReadOnlyList<InterventionScore> scores)
    {
        if (scores.Count == 0)
        {
            return;
        }

        var heroIds = scores.Select(s => s.HeroId).Distinct().ToList();
        var existingByKey = (await db.InterventionScores
            .Where(s => s.CommunityAreaId == areaId && heroIds.Contains(s.HeroId))
            .ToListAsync())
            .ToDictionary(s => (s.HeroId, s.CrimeCategory));

        foreach (var score in scores)
        {
            if (existingByKey.TryGetValue((score.HeroId, score.CrimeCategory), out var existing))
            {
                existing.NormalizedScore = score.NormalizedScore;
                existing.ProjectedEffectPercent = score.ProjectedEffectPercent;
                existing.ComputedAt = score.ComputedAt;
            }
            else
            {
                db.InterventionScores.Add(score);
            }
        }

        await db.SaveChangesAsync();
    }

    public static async Task EnsurePersistedAsync(
        SuperHeroOpsDbContext db, int areaId, IReadOnlyList<Hero> selectedHeroes)
    {
        if (selectedHeroes.Count == 0)
        {
            return;
        }

        var selectedIds = selectedHeroes.Select(h => h.Id).ToList();
        var persistedHeroIds = (await db.InterventionScores
            .Where(s => s.CommunityAreaId == areaId && selectedIds.Contains(s.HeroId))
            .Select(s => s.HeroId)
            .Distinct()
            .ToListAsync())
            .ToHashSet();

        if (selectedIds.All(persistedHeroIds.Contains))
        {
            return;
        }

        var computed = await ComputeAsync(db, areaId, selectedHeroes);
        await UpsertAsync(db, areaId, computed.Scores);
    }
}
