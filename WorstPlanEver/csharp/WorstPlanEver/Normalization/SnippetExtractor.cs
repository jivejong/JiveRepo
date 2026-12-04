namespace WorstPlanEver.Normalization;

public static class SnippetExtractor
{
    private const int ContextRadius = 3;
    private const int MaxSnippetLines = 25;

    public static string Extract(string targetDir, string relativeFilePath, int startLine, int endLine)
    {
        if (string.IsNullOrWhiteSpace(relativeFilePath))
        {
            return string.Empty;
        }

        string fullPath = Path.GetFullPath(Path.Combine(targetDir, relativeFilePath));
        if (!File.Exists(fullPath))
        {
            return string.Empty;
        }

        string[] lines = File.ReadAllLines(fullPath);
        if (lines.Length == 0)
        {
            return string.Empty;
        }

        int safeStart = Math.Clamp(startLine, 1, lines.Length);
        int safeEnd = Math.Clamp(Math.Max(endLine, safeStart), safeStart, lines.Length);
        int windowStart = Math.Max(1, safeStart - ContextRadius);
        int windowEnd = Math.Min(lines.Length, safeEnd + ContextRadius);

        if (windowEnd - windowStart + 1 > MaxSnippetLines)
        {
            windowEnd = windowStart + MaxSnippetLines - 1;
        }

        int width = windowEnd.ToString().Length;
        var formatted = new string[windowEnd - windowStart + 1];
        for (int i = 0; i < formatted.Length; i++)
        {
            int lineNum = windowStart + i;
            formatted[i] = $"{lineNum.ToString().PadLeft(width)} | {lines[lineNum - 1]}";
        }

        return string.Join("\n", formatted);
    }
}
