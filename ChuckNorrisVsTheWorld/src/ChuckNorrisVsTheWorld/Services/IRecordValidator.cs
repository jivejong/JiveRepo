using ChuckNorrisVsTheWorld.Domain;

namespace ChuckNorrisVsTheWorld.Services;

public sealed record ValidationResult(bool IsValid, string? ErrorMessage = null);

public interface IRecordValidator
{
    ValidationResult Validate(DefeatRecord candidate);
    ValidationResult CheckDominance(string field, string text);
}
