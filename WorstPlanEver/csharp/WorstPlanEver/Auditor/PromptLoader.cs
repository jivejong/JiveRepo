using System.Reflection;

namespace WorstPlanEver.Auditor;

public static class PromptLoader
{
    private const string PersonaResourceName = "WorstPlanEver.Prompts.persona-core.md";
    private const string AuditorResourceName = "WorstPlanEver.Prompts.terraform-auditor.xml";
    private const string IncludePlaceholder = "<!-- Include prompts/methodologies/persona-core.md here -->";

    public static string LoadSystemPrompt()
    {
        Assembly assembly = typeof(PromptLoader).Assembly;
        string personaCore = ReadEmbeddedResource(assembly, PersonaResourceName);
        string auditorTemplate = ReadEmbeddedResource(assembly, AuditorResourceName);

        if (!auditorTemplate.Contains(IncludePlaceholder, StringComparison.Ordinal))
        {
            throw new InvalidOperationException(
                $"Embedded prompt '{AuditorResourceName}' is missing placeholder '{IncludePlaceholder}'.");
        }

        return auditorTemplate.Replace(IncludePlaceholder, personaCore.Trim(), StringComparison.Ordinal);
    }

    private static string ReadEmbeddedResource(Assembly assembly, string resourceName)
    {
        using Stream? stream = assembly.GetManifestResourceStream(resourceName);
        if (stream is null)
        {
            throw new InvalidOperationException($"Missing embedded prompt resource '{resourceName}'.");
        }

        using var reader = new StreamReader(stream);
        return reader.ReadToEnd();
    }
}
