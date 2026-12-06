using System.Text;
using Federation;
using Microsoft.AspNetCore.WebUtilities;
using Npgsql;

// Only containers set LISTEN_HOST; run on the host, the service stays on loopback.
var address = $"http://{Environment.GetEnvironmentVariable("LISTEN_HOST") ?? "127.0.0.1"}:8082";
// A connect to a stopped Postgres container can hang instead of being refused.
const int ConnectTimeoutSeconds = 2;

string[] requiredVariables = ["DATABASE_URL", "GEMINI_API_KEY"];
var missingVariables = requiredVariables
    .Where(name => string.IsNullOrEmpty(Environment.GetEnvironmentVariable(name)))
    .ToArray();
if (missingVariables.Length > 0)
{
    Console.Error.WriteLine($"environment variables not set: {string.Join(", ", missingVariables)}");
    return 1;
}

if (!Uri.TryCreate(Environment.GetEnvironmentVariable("DATABASE_URL"), UriKind.Absolute, out var databaseUrl)
    || databaseUrl.Scheme is not ("postgresql" or "postgres"))
{
    Console.Error.WriteLine("DATABASE_URL is not a postgresql://user:password@host:port/database URL");
    return 1;
}

var builder = WebApplication.CreateBuilder(args);
// Any caller string is a valid X-Trace-Id, and Kestrel's default rejects header bytes that are not UTF-8.
builder.WebHost.ConfigureKestrel(kestrel =>
{
    kestrel.RequestHeaderEncodingSelector = _ => Encoding.Latin1;
    kestrel.ResponseHeaderEncodingSelector = _ => Encoding.Latin1;
});
builder.Services.AddCors();
builder.Services.AddSingleton(_ => NpgsqlDataSource.Create(ConnectionString(databaseUrl)));

var app = builder.Build();
app.UseCors(policy => policy.AllowAnyOrigin().AllowAnyMethod().AllowAnyHeader().WithExposedHeaders("X-Trace-Id"));
app.Use(TraceRequest);
app.MapRoutes();
app.Run(address);
return 0;

static string ConnectionString(Uri databaseUrl)
{
    var credentials = databaseUrl.UserInfo.Split(':', 2).Select(Uri.UnescapeDataString).ToArray();
    return new NpgsqlConnectionStringBuilder
    {
        Host = databaseUrl.Host,
        Port = databaseUrl.IsDefaultPort ? NpgsqlConnection.DefaultPort : databaseUrl.Port,
        Database = databaseUrl.AbsolutePath.TrimStart('/'),
        Username = credentials[0],
        Password = credentials.ElementAtOrDefault(1),
        MinPoolSize = 5,
        MaxPoolSize = 10,
        Timeout = ConnectTimeoutSeconds,
    }.ConnectionString;
}

static async Task TraceRequest(HttpContext context, RequestDelegate next)
{
    string? callerTraceId = context.Request.Headers["X-Trace-Id"];
    context.TraceIdentifier = string.IsNullOrEmpty(callerTraceId) ? Guid.NewGuid().ToString() : callerTraceId;
    context.Response.Headers["X-Trace-Id"] = context.TraceIdentifier;
    try
    {
        await next(context);
    }
    catch (Problem problem)
    {
        await WriteProblem(context, problem);
    }
}

static Task WriteProblem(HttpContext context, Problem problem)
{
    context.Response.StatusCode = problem.Status;
    var details = new
    {
        Type = "about:blank",
        // RFC 9110 renamed 422, and ASP.NET still reports the old phrase.
        Title = problem.Status == 422 ? "Unprocessable Content" : ReasonPhrases.GetReasonPhrase(problem.Status),
        problem.Status,
        Detail = problem.Message,
        TraceId = context.TraceIdentifier,
    };
    return context.Response.WriteAsJsonAsync(details, Wire.Json, "application/problem+json");
}
