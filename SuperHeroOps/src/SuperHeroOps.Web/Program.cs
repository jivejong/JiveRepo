using Microsoft.EntityFrameworkCore;
using SuperHeroOps.Data;
using SuperHeroOps.Data.Configuration;
using SuperHeroOps.Web.Components;
using SuperHeroOps.Web.Services;

EnvFileLoader.LoadFromRepoRootIfPresent();

var builder = WebApplication.CreateBuilder(args);

builder.Services.AddRazorComponents()
    .AddInteractiveServerComponents();

// Use IDbContextFactory rather than a scoped DbContext for long-lived Blazor Server circuits.
builder.Services.AddDbContextFactory<SuperHeroOpsDbContext>(options =>
{
    options.UseNpgsql(SuperHeroOpsDbContextOptionsFactory.ResolveConnectionString());
    options.UseSnakeCaseNamingConvention();
});
builder.Services.AddHttpClient<GeminiHeroReportService>();

var app = builder.Build();

using (var scope = app.Services.CreateScope())
{
    var dbFactory = scope.ServiceProvider.GetRequiredService<IDbContextFactory<SuperHeroOpsDbContext>>();
    await using var db = await dbFactory.CreateDbContextAsync();
    await db.Database.MigrateAsync();
    await HeroSeedLoader.LoadIfEmptyAsync(db);
}

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Error", createScopeForErrors: true);
    app.UseHsts();
}
app.UseStatusCodePagesWithReExecute("/not-found", createScopeForStatusCodePages: true);
app.UseHttpsRedirection();

app.UseAntiforgery();

app.MapStaticAssets();
app.MapRazorComponents<App>()
    .AddInteractiveServerRenderMode();

app.Run();

public partial class Program;
