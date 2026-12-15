using SuperHeroOps.Core;

namespace SuperHeroOps.Web.Services;

// The hero IDs chosen on the selection pages, capped at DeploymentSelection.MaxHeroes.
// The URL's heroIds query parameters are the source of truth; each page reloads this
// from them, so the cart survives moving between search, results, and the checklist.
public sealed class DeploymentCart
{
    private readonly HashSet<int> _heroIds = [];

    public IReadOnlyCollection<int> HeroIds => _heroIds;
    public int Count => _heroIds.Count;
    public bool IsFull => _heroIds.Count >= DeploymentSelection.MaxHeroes;

    public bool Contains(int heroId) => _heroIds.Contains(heroId);

    public void LoadFrom(IEnumerable<int>? heroIds)
    {
        _heroIds.Clear();
        _heroIds.UnionWith(DeploymentSelection.NormalizeHeroIds(heroIds));
    }

    public void Add(int heroId)
    {
        if (!IsFull)
        {
            _heroIds.Add(heroId);
        }
    }

    public void Remove(int heroId) => _heroIds.Remove(heroId);

    public void Clear() => _heroIds.Clear();

    public List<Hero> SelectFrom(IEnumerable<Hero>? roster) =>
        roster?.Where(h => _heroIds.Contains(h.Id)).ToList() ?? [];
}
