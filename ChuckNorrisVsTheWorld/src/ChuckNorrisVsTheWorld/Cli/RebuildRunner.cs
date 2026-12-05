using ChuckNorrisVsTheWorld.Clients;
using ChuckNorrisVsTheWorld.Data;
using ChuckNorrisVsTheWorld.Domain;
using ChuckNorrisVsTheWorld.Services;

namespace ChuckNorrisVsTheWorld.Cli;

public sealed class RebuildRunner(
    IDefeatStore store,
    IGeminiClient gemini,
    IRecordValidator validator,
    ContentStore contentStore)
{
    public async Task<(bool Replaced, string Message)> RunAsync(CancellationToken cancellationToken = default)
    {
        await store.InitializeAsync();
        string reference = contentStore.LoadReferenceMarkdown();
        string currentLore = contentStore.LoadRawLoreMarkdown();
        IReadOnlyList<string> forbiddenWords = contentStore.LoadForbiddenWords();
        IReadOnlyList<DefeatRecord> qualifying = await store.GetQualifyingForRebuildAsync();

        IReadOnlySet<string> requiredIds = ContentStore.ExtractReferenceIds(currentLore);
        var rebuilt = await gemini.RebuildLoreAndProfileAsync(reference, currentLore, qualifying, forbiddenWords, cancellationToken);

        if (string.IsNullOrWhiteSpace(rebuilt.LoreMarkdown))
            return (false, "Rebuild aborted: rebuilt lore narrative was empty.");

        IReadOnlySet<string> rebuiltIds = ContentStore.ExtractReferenceIds(rebuilt.LoreMarkdown);
        string[] missingIds = requiredIds.Where(id => !rebuiltIds.Contains(id)).OrderBy(id => id, StringComparer.Ordinal).ToArray();
        if (missingIds.Length > 0)
            return (false, $"Rebuild aborted: missing cited Reference IDs: {string.Join(", ", missingIds)}.");

        var dominanceFailure = CheckAllDominance(rebuilt);
        if (dominanceFailure is not null)
            return (false, $"Rebuild aborted: {dominanceFailure.ErrorMessage}");

        var dynamicProfile = new DynamicProfile(
            rebuilt.Abilities,
            rebuilt.NotableFeats,
            rebuilt.NotableTraits,
            rebuilt.OtherSignatureMoves.Where(m => !m.Trim().Equals("Roundhouse Kick", StringComparison.OrdinalIgnoreCase)).ToArray());

        contentStore.ReplaceLoreAndDynamicProfile(rebuilt.LoreMarkdown, dynamicProfile);
        return (true, $"Rebuilt Lore.md and profile.dynamic.json ({qualifying.Count} qualifying record(s), {requiredIds.Count} Reference IDs preserved).");
    }

    private ValidationResult? CheckAllDominance(RebuildResultDto rebuilt)
    {
        var loreCheck = validator.CheckDominance("LoreMarkdown", rebuilt.LoreMarkdown);
        if (!loreCheck.IsValid) return loreCheck;

        IEnumerable<(string Field, string Text)> items = rebuilt.Abilities.Select(s => ("Abilities", s))
            .Concat(rebuilt.NotableFeats.Select(s => ("NotableFeats", s)))
            .Concat(rebuilt.NotableTraits.Select(s => ("NotableTraits", s)))
            .Concat(rebuilt.OtherSignatureMoves.Select(s => ("OtherSignatureMoves", s)));

        foreach (var (field, text) in items)
        {
            var check = validator.CheckDominance(field, text);
            if (!check.IsValid) return check;
        }

        return null;
    }
}
