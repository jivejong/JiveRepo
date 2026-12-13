using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Logging;
using Npgsql;
using SuperHeroOps.Core;
using SuperHeroOps.Data;
using SuperHeroOps.Ingestion.Crime;

namespace SuperHeroOps.Integration.Tests;

[CollectionDefinition("Postgres")]
public sealed class PostgresCollection : ICollectionFixture<PostgresTestFixture>;

public sealed class PostgresTestFixture : IAsyncLifetime
{
    private const string AdminConnectionString =
        "Host=localhost;Port=5434;Database=postgres;Username=superheroops;Password=superheroops";

    public const string ConnectionString =
        "Host=localhost;Port=5434;Database=superheroops_test;Username=superheroops;Password=superheroops";

    public IDbContextFactory<SuperHeroOpsDbContext> DbFactory { get; } = new TestDbContextFactory();

    public async Task InitializeAsync()
    {
        await using (var admin = new NpgsqlConnection(AdminConnectionString))
        {
            await admin.OpenAsync();
            await using var checkCmd = new NpgsqlCommand(
                "SELECT 1 FROM pg_database WHERE datname = 'superheroops_test'", admin);
            var exists = await checkCmd.ExecuteScalarAsync();
            if (exists is null)
            {
                await using var createCmd = new NpgsqlCommand("CREATE DATABASE superheroops_test", admin);
                await createCmd.ExecuteNonQueryAsync();
            }
        }

        await using var db = await DbFactory.CreateDbContextAsync();
        await db.Database.MigrateAsync();
    }

    public Task DisposeAsync() => Task.CompletedTask;

    public async Task ResetDataAsync(bool seedAreas = true, params Hero[] heroes)
    {
        await using var db = await DbFactory.CreateDbContextAsync();
        await db.InterventionScores.ExecuteDeleteAsync();
        await db.HeroReports.ExecuteDeleteAsync();
        await db.CrimeIncidents.ExecuteDeleteAsync();
        await db.Heroes.ExecuteDeleteAsync();
        await db.CommunityAreas.ExecuteDeleteAsync();

        if (seedAreas)
        {
            await CrimeIngestion.SeedCommunityAreasAsync(db);
        }

        if (heroes.Length > 0)
        {
            db.Heroes.AddRange(heroes);
            await db.SaveChangesAsync();
        }
    }

    public static readonly DateTime SampleOccurredAt = new(2026, 12, 1, 10, 0, 0, DateTimeKind.Unspecified);

    public static Hero MakeHero(
        int id,
        string name,
        int intelligence = 50,
        int strength = 50,
        int speed = 50,
        int durability = 50,
        int power = 50,
        int combat = 50,
        string? publisher = "DC Comics",
        string? fullName = null,
        string? aliases = null)
        => new()
        {
            Id = id,
            Name = name,
            Publisher = publisher,
            Alignment = "good",
            Intelligence = intelligence,
            Strength = strength,
            Speed = speed,
            Durability = durability,
            Power = power,
            Combat = combat,
            FullName = fullName,
            Aliases = aliases,
        };

    private sealed class TestDbContextFactory : IDbContextFactory<SuperHeroOpsDbContext>
    {
        private readonly DbContextOptions<SuperHeroOpsDbContext> _options =
            new DbContextOptionsBuilder<SuperHeroOpsDbContext>()
                .UseNpgsql(ConnectionString)
                .UseSnakeCaseNamingConvention()
                .Options;

        public SuperHeroOpsDbContext CreateDbContext() => new(_options);
    }
}

public sealed class StubHttpMessageHandler(Func<HttpRequestMessage, int, HttpResponseMessage> responder)
    : HttpMessageHandler
{
    public int CallCount { get; private set; }

    protected override Task<HttpResponseMessage> SendAsync(
        HttpRequestMessage request, CancellationToken cancellationToken)
    {
        CallCount++;
        return Task.FromResult(responder(request, CallCount));
    }
}

public sealed class CapturingLogger<T> : ILogger<T>
{
    public List<string> Messages { get; } = [];

    public IDisposable? BeginScope<TState>(TState state) where TState : notnull => null;
    public bool IsEnabled(LogLevel logLevel) => true;

    public void Log<TState>(
        LogLevel logLevel, EventId eventId, TState state, Exception? exception, Func<TState, Exception?, string> formatter)
        => Messages.Add(formatter(state, exception));
}
