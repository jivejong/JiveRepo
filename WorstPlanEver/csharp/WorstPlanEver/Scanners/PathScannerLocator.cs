namespace WorstPlanEver.Scanners;

public sealed class PathScannerLocator : IScannerLocator
{
    public string? FindExecutable(string name)
    {
        string? pathEnv = Environment.GetEnvironmentVariable("PATH");
        if (string.IsNullOrWhiteSpace(pathEnv))
        {
            return null;
        }

        string[] candidates = GetCandidateNames(name);
        foreach (string rawDir in pathEnv.Split(Path.PathSeparator, StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
        {
            string? match = FindInDirectory(rawDir, candidates);
            if (match is not null)
            {
                return match;
            }
        }

        return null;
    }

    private static string[] GetCandidateNames(string name)
    {
        if (!OperatingSystem.IsWindows() || Path.HasExtension(name))
        {
            return [name];
        }

        string? pathExt = Environment.GetEnvironmentVariable("PATHEXT");
        string[] extensions = string.IsNullOrWhiteSpace(pathExt)
            ? [".exe", ".cmd", ".bat"]
            : pathExt.Split(';', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);

        return extensions.Select(ext => name + ext).ToArray();
    }

    private static string? FindInDirectory(string directory, string[] candidates)
    {
        foreach (string candidate in candidates)
        {
            string fullPath = Path.Combine(directory, candidate);
            if (File.Exists(fullPath))
            {
                return fullPath;
            }
        }

        return null;
    }
}
