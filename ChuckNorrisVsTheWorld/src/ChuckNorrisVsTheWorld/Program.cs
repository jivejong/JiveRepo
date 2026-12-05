using ChuckNorrisVsTheWorld.Cli;
using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Components;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Services;
using Microsoft.AspNetCore.DataProtection;

const string DefaultDbPath = "chucknorris.db";

string? webRoot = !Directory.Exists("wwwroot") && Directory.Exists(Path.Combine("src", "ChuckNorrisVsTheWorld", "wwwroot"))
    ? Path.GetFullPath(Path.Combine("src", "ChuckNorrisVsTheWorld", "wwwroot"))
    : null;

string assetsDir = Directory.Exists("assets")
    ? Path.GetFullPath("assets")
    : Path.GetFullPath(Path.Combine("..", "..", "assets"));

var builder = WebApplication.CreateBuilder(new WebApplicationOptions { Args = args, WebRootPath = webRoot });
builder.Services.AddSingleton<IDataProtectionProvider, EphemeralDataProtectionProvider>();
builder.Services.AddSingleton(new ContentStore(assetsDir));
builder.Services.AddSingleton<IContentStore>(sp => sp.GetRequiredService<ContentStore>());
builder.Services.AddSingleton<IRecordValidator>(sp =>
    new RecordValidator(sp.GetRequiredService<ContentStore>().LoadForbiddenWords()));
builder.Services.AddSingleton<IDefeatStore>(_ => new DefeatStore($"Data Source={DefaultDbPath}"));
builder.Services.AddHttpClient<IJokeSourceClient, JokeSourceClient>(client =>
{
    client.BaseAddress = new Uri(JokeSourceClient.BaseUrl);
    client.Timeout = TimeSpan.FromSeconds(3);
});
builder.Services.AddHttpClient<IGeminiClient, GeminiClient>(client =>
{
    client.BaseAddress = new Uri(GeminiClient.BaseUrl);
    client.Timeout = TimeSpan.FromSeconds(25);
});
builder.Services.AddScoped<DashboardState>();
builder.Services.AddScoped<Matcher>();
builder.Services.AddScoped<SubmissionPipeline>();
builder.Services.AddTransient<IngestRunner>();
builder.Services.AddTransient<RebuildRunner>();
builder.Services.AddRazorComponents().AddInteractiveServerComponents();

var app = builder.Build();

if (args.Length > 0 && args[0].Equals("ingest", StringComparison.OrdinalIgnoreCase))
{
    if (args.Length < 2 || string.IsNullOrWhiteSpace(args[1]))
    {
        Console.Error.WriteLine("Usage: ingest <csvPath>");
        return 1;
    }

    try
    {
        var runner = app.Services.GetRequiredService<IngestRunner>();
        var result = await runner.RunAsync(args[1]);
        Console.WriteLine(result.Message);
        return 0;
    }
    catch (Exception ex)
    {
        Console.Error.WriteLine($"Ingest failed for '{args[1]}': {ex.Message}");
        return 1;
    }
}

if (args.Length > 0 && args[0].Equals("rebuild", StringComparison.OrdinalIgnoreCase))
{
    try
    {
        var runner = app.Services.GetRequiredService<RebuildRunner>();
        var result = await runner.RunAsync();
        if (result.Replaced)
        {
            Console.WriteLine(result.Message);
            return 0;
        }

        Console.Error.WriteLine(result.Message);
        return 1;
    }
    catch (Exception ex)
    {
        Console.Error.WriteLine($"Rebuild failed: {ex.Message}");
        return 1;
    }
}

await app.Services.GetRequiredService<IDefeatStore>().InitializeAsync();

app.UseStaticFiles();
app.UseAntiforgery();
app.MapRazorComponents<App>().AddInteractiveServerRenderMode();
await app.RunAsync();
return 0;
