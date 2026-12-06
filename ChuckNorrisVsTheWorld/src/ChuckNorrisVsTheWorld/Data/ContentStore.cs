using System.Text.Json;
using System.Text.RegularExpressions;
using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Data;

public interface IContentStore
{
    Task<string> GetDisplayLoreAsync();
}

public sealed class ContentStore(string assetsDirectory) : IContentStore
{
    private static readonly JsonSerializerOptions JsonOptions = new() { PropertyNameCaseInsensitive = true };
    private static readonly JsonSerializerOptions WriteJsonOptions = new() { WriteIndented = true, PropertyNamingPolicy = JsonNamingPolicy.CamelCase };
    private static readonly Regex ReferenceTagRegex = new(@"\\?\[\s*[FRJ]\d+[a-z]?(?:\s*,\s*[FRJ]\d+[a-z]?)*\s*\\?\]", RegexOptions.Compiled);
    private static readonly Regex ReferenceIdRegex = new(@"[FRJ]\d+[a-z]?", RegexOptions.Compiled);
    private static readonly Regex HorizontalSpacesRegex = new(@"[ \t]{2,}", RegexOptions.Compiled);
    private static readonly Regex SpaceBeforePunctuationRegex = new(@"[ \t]+([.,;:!?])", RegexOptions.Compiled);
    private static readonly Regex TrailingLineSpacesRegex = new(@"[ \t]+(?=\r?$)", RegexOptions.Multiline | RegexOptions.Compiled);

    public IReadOnlyList<string> LoadForbiddenWords() => LoadWordList("forbidden-words.txt");

    public IReadOnlyList<string> LoadBlockedWords() => LoadWordList("blocked-words.txt");

    private IReadOnlyList<string> LoadWordList(string fileName)
    {
        string path = Path.Combine(assetsDirectory, fileName);
        if (!File.Exists(path))
            throw new FileNotFoundException($"Word list file not found: {path}", path);

        return File.ReadLines(path)
            .Select(line => line.Trim())
            .Where(line => line.Length > 0 && !line.StartsWith('#'))
            .Distinct(StringComparer.OrdinalIgnoreCase)
            .ToArray();
    }

    public string LoadReferenceMarkdown()
    {
        string path = Path.Combine(assetsDirectory, "Reference.md");
        if (!File.Exists(path))
            throw new FileNotFoundException($"Reference document not found: {path}", path);

        return File.ReadAllText(path);
    }

    public FixedProfile LoadFixedProfile()
    {
        var raw = ReadJson<FixedProfile>("profile.fixed.json");
        var normalizedAttributes = raw.Attributes.Keys.ToDictionary(k => k, _ => "∞", StringComparer.Ordinal);
        return raw with
        {
            Attributes = normalizedAttributes,
            FirstSignatureMove = "Roundhouse Kick",
            Weaknesses = ["None"]
        };
    }

    public DynamicProfile LoadDynamicProfile() => ReadJson<DynamicProfile>("profile.dynamic.json");

    public string LoadRawLoreMarkdown()
    {
        string path = Path.Combine(assetsDirectory, "Lore.md");
        if (!File.Exists(path))
            throw new FileNotFoundException($"Lore document not found: {path}", path);

        return File.ReadAllText(path);
    }

    public async Task<string> GetDisplayLoreAsync() => StripReferenceTags(await Task.FromResult(LoadRawLoreMarkdown()));

    public static IReadOnlySet<string> ExtractReferenceIds(string markdown)
    {
        var ids = new HashSet<string>(StringComparer.Ordinal);
        foreach (Match block in ReferenceTagRegex.Matches(markdown))
        {
            foreach (Match id in ReferenceIdRegex.Matches(block.Value))
                ids.Add(id.Value);
        }

        return ids;
    }

    public void ReplaceLoreAndDynamicProfile(string loreMarkdown, DynamicProfile dynamicProfile)
    {
        WriteAtomically(Path.Combine(assetsDirectory, "Lore.md"), loreMarkdown);
        WriteAtomically(Path.Combine(assetsDirectory, "profile.dynamic.json"), JsonSerializer.Serialize(dynamicProfile, WriteJsonOptions));
    }

    private static void WriteAtomically(string targetPath, string content)
    {
        string tempPath = $"{targetPath}.{Guid.NewGuid():N}.tmp";
        File.WriteAllText(tempPath, content);
        File.Move(tempPath, targetPath, overwrite: true);
    }

    public static string StripReferenceTags(string markdown)
    {
        string stripped = ReferenceTagRegex.Replace(markdown, string.Empty);
        stripped = HorizontalSpacesRegex.Replace(stripped, " ");
        stripped = SpaceBeforePunctuationRegex.Replace(stripped, "$1");
        return TrailingLineSpacesRegex.Replace(stripped, string.Empty);
    }

    private T ReadJson<T>(string fileName)
    {
        string path = Path.Combine(assetsDirectory, fileName);
        if (!File.Exists(path))
            throw new FileNotFoundException($"Asset file not found: {path}", path);

        return JsonSerializer.Deserialize<T>(File.ReadAllText(path), JsonOptions)
            ?? throw new InvalidOperationException($"Asset file '{path}' deserialized to null.");
    }
}
