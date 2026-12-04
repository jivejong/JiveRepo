using System.Text.Json;
using System.Text.Json.Serialization;

namespace WorstPlanEver.Normalization;

public sealed record SarifLog(IReadOnlyList<SarifRun>? Runs);

public sealed record SarifRun(SarifTool? Tool, IReadOnlyList<SarifResult>? Results);

public sealed record SarifTool(SarifDriver? Driver);

public sealed record SarifDriver(IReadOnlyList<SarifRule>? Rules);

public sealed record SarifRule(
    string? Id,
    string? HelpUri,
    SarifRuleConfiguration? DefaultConfiguration,
    Dictionary<string, JsonElement>? Properties);

public sealed record SarifRuleConfiguration(string? Level);

public sealed record SarifResult(
    string? RuleId,
    int? RuleIndex,
    string? Level,
    SarifMessage? Message,
    IReadOnlyList<SarifLocation>? Locations,
    Dictionary<string, JsonElement>? Properties);

public sealed record SarifMessage(string? Text);

public sealed record SarifLocation(SarifPhysicalLocation? PhysicalLocation);

public sealed record SarifPhysicalLocation(SarifArtifactLocation? ArtifactLocation, SarifRegion? Region);

public sealed record SarifArtifactLocation(string? Uri);

public sealed record SarifRegion(int? StartLine, int? EndLine);

[JsonSourceGenerationOptions(PropertyNameCaseInsensitive = true)]
[JsonSerializable(typeof(SarifLog))]
public sealed partial class SarifJsonContext : JsonSerializerContext;
