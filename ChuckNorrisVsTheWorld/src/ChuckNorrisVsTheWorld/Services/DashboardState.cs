namespace ChuckNorrisVsTheWorld.Services;

public sealed class DashboardState
{
    public event Action? Changed;

    public void NotifyChanged() => Changed?.Invoke();
}
