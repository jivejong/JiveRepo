using System.Globalization;
using System.Text.Json;
using WorstPlanEver.Scanners;

namespace WorstPlanEver.Normalization;

public static class SarifNormalizer
{
    public static IReadOnlyList<NormalizedFinding> Normalize(
        IReadOnlyList<RawScannerOutput> outputs,
        string targetDir)
    {
        var deduped = new Dictionary<(string FilePath, int StartLine, string RuleId), NormalizedFinding>();
        var order = new List<(string FilePath, int StartLine, string RuleId)>();

        foreach (RawScannerOutput output in outputs)
        {
            if (string.IsNullOrWhiteSpace(output.SarifJson))
            {
                continue;
            }

            SarifLog? log = DeserializeSarif(output);
            if (log?.Runs is null)
            {
                continue;
            }

            foreach (SarifRun run in log.Runs)
            {
                AddRunFindings(output.SourceTool, run, targetDir, deduped, order);
            }
        }

        return order.Select(key => deduped[key]).ToList();
    }

    private static SarifLog? DeserializeSarif(RawScannerOutput output)
    {
        try
        {
            return JsonSerializer.Deserialize(output.SarifJson, SarifJsonContext.Default.SarifLog);
        }
        catch (JsonException ex)
        {
            throw new InvalidDataException(
                $"Failed to parse SARIF output from '{output.SourceTool}': {ex.Message}", ex);
        }
    }

    private static void AddRunFindings(
        string sourceTool,
        SarifRun run,
        string targetDir,
        Dictionary<(string FilePath, int StartLine, string RuleId), NormalizedFinding> deduped,
        List<(string FilePath, int StartLine, string RuleId)> order)
    {
        if (run.Results is null)
        {
            return;
        }

        IReadOnlyList<SarifRule> rulesByIndex = run.Tool?.Driver?.Rules ?? [];
        var rulesById = new Dictionary<string, SarifRule>(StringComparer.Ordinal);
        foreach (SarifRule rule in rulesByIndex)
        {
            if (!string.IsNullOrWhiteSpace(rule.Id))
            {
                rulesById.TryAdd(rule.Id, rule);
            }
        }

        foreach (SarifResult result in run.Results)
        {
            SarifRule? rule = ResolveRule(result, rulesById, rulesByIndex);
            NormalizedFinding finding = BuildFinding(sourceTool, result, rule, targetDir);
            var key = (finding.FilePath, finding.StartLine, finding.RuleId);

            if (deduped.TryGetValue(key, out NormalizedFinding? existing))
            {
                deduped[key] = MergeFindings(existing, finding);
            }
            else
            {
                deduped[key] = finding;
                order.Add(key);
            }
        }
    }

    private static SarifRule? ResolveRule(
        SarifResult result,
        Dictionary<string, SarifRule> rulesById,
        IReadOnlyList<SarifRule> rulesByIndex)
    {
        if (!string.IsNullOrWhiteSpace(result.RuleId) && rulesById.TryGetValue(result.RuleId, out SarifRule? byId))
        {
            return byId;
        }

        if (result.RuleIndex is int index && index >= 0 && index < rulesByIndex.Count)
        {
            return rulesByIndex[index];
        }

        return null;
    }

    private static NormalizedFinding BuildFinding(
        string sourceTool,
        SarifResult result,
        SarifRule? rule,
        string targetDir)
    {
        string ruleId = !string.IsNullOrWhiteSpace(result.RuleId)
            ? result.RuleId
            : rule?.Id ?? "unknown";
        SarifPhysicalLocation? physical = result.Locations?.FirstOrDefault()?.PhysicalLocation;
        string filePath = NormalizeFilePath(physical?.ArtifactLocation?.Uri, targetDir);
        int startLine = Math.Max(1, physical?.Region?.StartLine ?? 1);
        int endLine = Math.Max(startLine, physical?.Region?.EndLine ?? startLine);
        Severity severity = MapSeverity(result, rule);
        string message = result.Message?.Text?.Trim() ?? string.Empty;
        string? helpUri = string.IsNullOrWhiteSpace(rule?.HelpUri) ? null : rule.HelpUri;
        string snippet = SnippetExtractor.Extract(targetDir, filePath, startLine, endLine);

        return new NormalizedFinding(
            sourceTool,
            ruleId,
            severity,
            filePath,
            startLine,
            endLine,
            message,
            helpUri,
            snippet);
    }

    private static string NormalizeFilePath(string? rawUri, string targetDir)
    {
        if (string.IsNullOrWhiteSpace(rawUri))
        {
            return string.Empty;
        }

        string path = Uri.TryCreate(rawUri, UriKind.Absolute, out Uri? uri) && uri.IsFile
            ? uri.LocalPath
            : Uri.UnescapeDataString(rawUri);

        if (Path.IsPathRooted(path))
        {
            path = Path.GetRelativePath(targetDir, path);
        }

        string posix = path.Replace('\\', '/');
        while (posix.StartsWith("./", StringComparison.Ordinal))
        {
            posix = posix[2..];
        }

        return posix;
    }

    private static Severity MapSeverity(SarifResult result, SarifRule? rule)
    {
        if (TryMapSecuritySeverity(result.Properties, out Severity resultCvss) ||
            TryMapSecuritySeverity(rule?.Properties, out resultCvss))
        {
            return resultCvss;
        }

        if (TryMapExplicitSeverityOrTags(result.Properties, out Severity explicitSeverity) ||
            TryMapExplicitSeverityOrTags(rule?.Properties, out explicitSeverity))
        {
            return explicitSeverity;
        }

        string? level = result.Level ?? rule?.DefaultConfiguration?.Level;
        return level?.ToLowerInvariant() switch
        {
            "error" => Severity.High,
            "warning" => Severity.Medium,
            _ => Severity.Low
        };
    }

    private static bool TryMapSecuritySeverity(
        IReadOnlyDictionary<string, JsonElement>? properties,
        out Severity severity)
    {
        severity = default;
        if (properties is null || !TryGetPropertyIgnoreCase(properties, "security-severity", out JsonElement element))
        {
            return false;
        }

        double score;
        if (element.ValueKind == JsonValueKind.Number)
        {
            if (!element.TryGetDouble(out score))
            {
                return false;
            }
        }
        else if (element.ValueKind != JsonValueKind.String ||
                 !double.TryParse(element.GetString(), NumberStyles.Float, CultureInfo.InvariantCulture, out score))
        {
            return false;
        }

        severity = score switch
        {
            >= 9.0 => Severity.Critical,
            >= 7.0 => Severity.High,
            >= 4.0 => Severity.Medium,
            _ => Severity.Low
        };
        return true;
    }

    private static bool TryMapExplicitSeverityOrTags(
        IReadOnlyDictionary<string, JsonElement>? properties,
        out Severity severity)
    {
        severity = default;
        if (properties is null)
        {
            return false;
        }

        if (TryGetPropertyIgnoreCase(properties, "severity", out JsonElement sevElement) &&
            sevElement.ValueKind == JsonValueKind.String &&
            TryParseSeverityName(sevElement.GetString(), out severity))
        {
            return true;
        }

        if (!TryGetPropertyIgnoreCase(properties, "tags", out JsonElement tagsElement) ||
            tagsElement.ValueKind != JsonValueKind.Array)
        {
            return false;
        }

        foreach (JsonElement tag in tagsElement.EnumerateArray())
        {
            if (tag.ValueKind == JsonValueKind.String &&
                TryParseSeverityName(tag.GetString(), out severity))
            {
                return true;
            }
        }

        return false;
    }

    private static bool TryGetPropertyIgnoreCase(
        IReadOnlyDictionary<string, JsonElement> properties,
        string name,
        out JsonElement value)
    {
        if (properties.TryGetValue(name, out value))
        {
            return true;
        }

        foreach (KeyValuePair<string, JsonElement> pair in properties)
        {
            if (string.Equals(pair.Key, name, StringComparison.OrdinalIgnoreCase))
            {
                value = pair.Value;
                return true;
            }
        }

        value = default;
        return false;
    }

    private static bool TryParseSeverityName(string? value, out Severity severity)
    {
        Severity? parsed = value?.Trim().ToUpperInvariant() switch
        {
            "CRITICAL" => Severity.Critical,
            "HIGH" => Severity.High,
            "MEDIUM" => Severity.Medium,
            "LOW" => Severity.Low,
            _ => null
        };
        severity = parsed ?? default;
        return parsed.HasValue;
    }

    private static NormalizedFinding MergeFindings(NormalizedFinding existing, NormalizedFinding candidate)
    {
        NormalizedFinding primary = candidate.Severity > existing.Severity ? candidate : existing;
        NormalizedFinding secondary = ReferenceEquals(primary, existing) ? candidate : existing;

        string message = primary.Message;
        if (string.IsNullOrWhiteSpace(message) ||
            (!string.IsNullOrWhiteSpace(secondary.Message) && secondary.Message.Length > message.Length))
        {
            message = secondary.Message;
        }

        string? helpUri = !string.IsNullOrWhiteSpace(primary.HelpUri) ? primary.HelpUri : secondary.HelpUri;
        string snippet = !string.IsNullOrWhiteSpace(primary.CodeSnippet) ? primary.CodeSnippet : secondary.CodeSnippet;

        return primary with
        {
            EndLine = Math.Max(existing.EndLine, candidate.EndLine),
            Message = message,
            HelpUri = helpUri,
            CodeSnippet = snippet
        };
    }
}
