using SuperHeroOps.Core.Scoring;
using Xunit;

namespace SuperHeroOps.Core.Tests;

public class InterventionScoringTests
{
    private static Hero MakeHero(
        int id,
        int intelligence = 0,
        int strength = 0,
        int speed = 0,
        int durability = 0,
        int power = 0,
        int combat = 0)
        => new()
        {
            Id = id,
            Name = $"Hero {id}",
            Intelligence = intelligence,
            Strength = strength,
            Speed = speed,
            Durability = durability,
            Power = power,
            Combat = combat,
        };

    [Theory]
    [InlineData(CrimeCategory.Violent, 999, 10, 999, 30, 999, 20, 60)]
    [InlineData(CrimeCategory.Property, 25, 999, 15, 999, 999, 999, 40)]
    [InlineData(CrimeCategory.CriminalDamage, 999, 999, 12, 999, 18, 999, 30)]
    [InlineData(CrimeCategory.Narcotics, 40, 999, 999, 999, 10, 999, 50)]
    [InlineData(CrimeCategory.WeaponsViolation, 999, 8, 999, 999, 999, 22, 30)]
    [InlineData(CrimeCategory.DeceptivePractice, 77, 999, 999, 999, 999, 999, 77)]
    public void RawScore_R003_SumsConfiguredPowerstatsPerCategory(
        CrimeCategory category,
        int intelligence,
        int strength,
        int speed,
        int durability,
        int power,
        int combat,
        double expected)
    {
        var hero = MakeHero(1, intelligence, strength, speed, durability, power, combat);

        Assert.Equal(expected, InterventionScoring.RawScore(hero, category));
    }

    // Each hero is { id, strength, combat, durability } - the Violent category's stats.
    // Roster best is the 100 mark, not the theoretical 300 maximum.
    public static TheoryData<int[][], double[]> RosterCases => new()
    {
        { [[1, 20, 10, 10], [2, 10, 5, 5]], [100.0, 50.0] },      // relative to roster best
        { [[1, 30, 30, 30], [2, 30, 30, 30]], [100.0, 100.0] },   // ties both score 100
        { [[1, 5, 5, 5]], [100.0] },                              // single hero scores 100
        { [[1, 0, 0, 0], [2, 0, 0, 0]], [0.0, 0.0] },             // all-zero, no divide by zero
        { [], [] },                                               // empty roster returns empty
    };

    [Theory]
    [MemberData(nameof(RosterCases))]
    public void NormalizeRoster_R004_ScalesToRosterBest(int[][] heroes, double[] expected)
    {
        var roster = heroes
            .Select(h => MakeHero(h[0], strength: h[1], combat: h[2], durability: h[3]))
            .ToList();

        var normalized = InterventionScoring.NormalizeRoster(roster, CrimeCategory.Violent);

        Assert.Equal(expected.Length, normalized.Count);
        Assert.Equal(expected, roster.Select(h => normalized[h.Id]));
    }

    [Theory]
    [InlineData(-10.0, 0.0)]
    [InlineData(0.0, 0.0)]
    [InlineData(50.0, 20.0)]
    [InlineData(100.0, 40.0)]
    [InlineData(150.0, 40.0)]
    public void ProjectedEffectPercent_R005_IsLinearUpToCeiling(double normalizedScore, double expectedEffect)
    {
        Assert.Equal(expectedEffect, InterventionScoring.ProjectedEffectPercent(normalizedScore), precision: 6);
    }
}
