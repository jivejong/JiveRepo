using ChuckNorrisVsTheWorld.Services;
using Microsoft.AspNetCore.Components;

namespace ChuckNorrisVsTheWorld.Components;

public abstract class DashboardComponent : ComponentBase, IDisposable
{
    [Inject]
    private DashboardState DashboardState { get; set; } = default!;

    protected abstract Task LoadAsync();

    protected override async Task OnInitializedAsync()
    {
        DashboardState.Changed += HandleDashboardChanged;
        await LoadAsync();
    }

    private void HandleDashboardChanged() => _ = InvokeAsync(RefreshAsync);

    private async Task RefreshAsync()
    {
        await LoadAsync();
        StateHasChanged();
    }

    public void Dispose() => DashboardState.Changed -= HandleDashboardChanged;
}
