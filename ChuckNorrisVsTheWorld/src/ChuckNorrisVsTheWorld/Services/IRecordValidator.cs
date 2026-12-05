using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed record ValidationResult(
    bool IsValid,
    string? FailedField = null,
    string? ErrorMessage = null,
    bool IsDominanceFailure = false);

public interface IRecordValidator
{
    ValidationResult Validate(DefeatRecord candidate);
    ValidationResult CheckDominance(string field, string text);
}
