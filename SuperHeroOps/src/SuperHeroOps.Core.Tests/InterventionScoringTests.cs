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
            ImagePath = "images/heroes/test.jpg",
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

    [Fact]
    public void NormalizeRoster_IsRelativeToRosterNotTheoreticalMax()
    {
        // Neither hero comes close to the theoretical max of 300 (100+100+100),
        // but the better of the two should still normalize to exactly 100.
        var better = MakeHero(1, strength: 20, combat: 10, durability: 10);
        var worse = MakeHero(2, strength: 10, combat: 5, durability: 5);

        var normalized = InterventionScoring.NormalizeRoster([better, worse], CrimeCategory.Violent);

        Assert.Equal(100.0, normalized[1]);
        Assert.Equal(50.0, normalized[2]);
    }

    [Fact]
    public void NormalizeRoster_TiedHeroesBothScore100()
    {
        var a = MakeHero(1, strength: 30, combat: 30, durability: 30);
        var b = MakeHero(2, strength: 30, combat: 30, durability: 30);

        var normalized = InterventionScoring.NormalizeRoster([a, b], CrimeCategory.Violent);

        Assert.Equal(100.0, normalized[1]);
        Assert.Equal(100.0, normalized[2]);
    }

    [Fact]
    public void NormalizeRoster_SingleHeroScores100()
    {
        var solo = MakeHero(1, strength: 5, combat: 5, durability: 5);

        var normalized = InterventionScoring.NormalizeRoster([solo], CrimeCategory.Violent);

        Assert.Equal(100.0, normalized[1]);
    }

    [Fact]
    public void NormalizeRoster_AllZeroStatsAvoidsDivideByZero()
    {
        var a = MakeHero(1);
        var b = MakeHero(2);

        var normalized = InterventionScoring.NormalizeRoster([a, b], CrimeCategory.Violent);

        Assert.Equal(0.0, normalized[1]);
        Assert.Equal(0.0, normalized[2]);
    }

    [Fact]
    public void NormalizeRoster_EmptyRosterReturnsEmpty()
    {
        var normalized = InterventionScoring.NormalizeRoster([], CrimeCategory.Violent);

        Assert.Empty(normalized);
    }

    [Theory]
    [InlineData(-10.0, 0.0)]
    [InlineData(0.0, 0.0)]
    [InlineData(50.0, 20.0)]
    [InlineData(100.0, 40.0)]
    [InlineData(150.0, 40.0)]
    public void ProjectedEffectPercent_IsLinearUpToCeiling(double normalizedScore, double expectedEffect)
    {
        Assert.Equal(expectedEffect, InterventionScoring.ProjectedEffectPercent(normalizedScore), precision: 6);
    }
}
