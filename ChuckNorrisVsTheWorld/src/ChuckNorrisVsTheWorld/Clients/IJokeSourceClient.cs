namespace ChuckNorrisVsTheWorld.Clients;

public interface IJokeSourceClient
{
    Task<string?> FindUsableJokeAsync(string opponentName, CancellationToken cancellationToken = default);
}
