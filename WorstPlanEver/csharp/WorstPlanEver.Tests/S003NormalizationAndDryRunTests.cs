using WorstPlanEver.Cli;
using WorstPlanEver.Normalization;
using WorstPlanEver.Scanners;
using Xunit;

namespace WorstPlanEver.Tests;

[Trait("Category", "S003")]
public sealed class S003NormalizationAndDryRunTests
{
    [Fact]
    public void R002_SarifNormalizer_MapsTflintAndTrivyFindingsAndCvssSeverities()
    {
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s003-", 3);
        try
        {
            string trivySarif = """
            {
              "runs": [{
                "tool": {
                  "driver": {
                    "rules": [
                      { "id": "AVD-AWS-0001", "helpUri": "https://avd.aquasec.com/1", "properties": { "security-severity": "9.8" } },
                      { "id": "AVD-AWS-0002", "properties": { "security-severity": 7.5 } },
                      { "id": "AVD-AWS-0003", "properties": { "security-severity": "4.5" } },
                      { "id": "AVD-AWS-0004", "properties": { "security-severity": "2.0" } },
                      { "id": "AVD-AWS-0005", "properties": { "tags": ["HIGH"] } }
                    ]
                  }
                },
                "results": [
                  { "ruleId": "AVD-AWS-0001", "level": "error", "message": { "text": "crit" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "modules\\net\\main.tf" }, "region": { "startLine": 1 } } }] },
                  { "ruleId": "AVD-AWS-0002", "level": "error", "message": { "text": "high" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "./main.tf" }, "region": { "startLine": 1 } } }] },
                  { "ruleId": "AVD-AWS-0003", "level": "warning", "message": { "text": "med" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 1 } } }] },
                  { "ruleId": "AVD-AWS-0004", "level": "note", "message": { "text": "low" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 1 } } }] },
                  { "ruleId": "AVD-AWS-0005", "message": { "text": "tag-high" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 2 } } }] }
                ]
              }]
            }
            """;

            string tflintSarif = """
            {
              "runs": [{
                "results": [
                  { "ruleId": "terraform_unused", "level": "error", "message": { "text": "err" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 1 } } }] },
                  { "ruleId": "terraform_naming", "level": "warning", "message": { "text": "warn" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 2 } } }] },
                  { "ruleId": "terraform_comment", "level": "note", "message": { "text": "note" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": 3 } } }] }
                ]
              }]
            }
            """;

            IReadOnlyList<NormalizedFinding> findings = SarifNormalizer.Normalize(
                [new RawScannerOutput("trivy", trivySarif), new RawScannerOutput("tflint", tflintSarif)],
                tempDir.FullName);

            Assert.Equal(8, findings.Count);
            Assert.Equal(Severity.Critical, findings[0].Severity);
            Assert.Equal("modules/net/main.tf", findings[0].FilePath);
            Assert.Equal("https://avd.aquasec.com/1", findings[0].HelpUri);
            Assert.Equal(Severity.High, findings[1].Severity);
            Assert.Equal("main.tf", findings[1].FilePath);
            Assert.Equal(Severity.Medium, findings[2].Severity);
            Assert.Equal(Severity.Low, findings[3].Severity);
            Assert.Equal(Severity.High, findings[4].Severity);
            Assert.Equal(Severity.High, findings[5].Severity);
            Assert.Equal(Severity.Medium, findings[6].Severity);
            Assert.Equal(Severity.Low, findings[7].Severity);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Fact]
    public void R005_SarifNormalizer_DeduplicatesSameRuleAndLocation()
    {
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s003-", 5);
        try
        {
            string first = """
            { "runs": [{ "results": [{ "ruleId": "DUP-001", "level": "warning", "message": { "text": "short" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "./main.tf" }, "region": { "startLine": 2 } } }] }] }] }
            """;
            string second = """
            { "runs": [{ "tool": { "driver": { "rules": [{ "id": "DUP-001", "helpUri": "https://example.test/dup", "properties": { "security-severity": "8.0" } }] } }, "results": [{ "ruleId": "DUP-001", "level": "error", "message": { "text": "richer explanation" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": ".\\main.tf" }, "region": { "startLine": 2, "endLine": 4 } } }] }] }] }
            """;

            IReadOnlyList<NormalizedFinding> findings = SarifNormalizer.Normalize(
                [new RawScannerOutput("tflint", first), new RawScannerOutput("trivy", second)],
                tempDir.FullName);

            NormalizedFinding merged = Assert.Single(findings);
            Assert.Equal(Severity.High, merged.Severity);
            Assert.Equal(4, merged.EndLine);
            Assert.Equal("https://example.test/dup", merged.HelpUri);
            Assert.Equal("richer explanation", merged.Message);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Theory]
    [InlineData(30, 10, 10, 7, 7, 13)]
    [InlineData(50, 5, 40, 25, 2, 26)]
    public void R006_SarifNormalizer_ExtractsNumberedSnippetsAndCapsAt25Lines(
        int totalLines, int startLine, int endLine, int expectedCount, int expectedFirst, int expectedLast)
    {
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s003-", totalLines);
        try
        {
            string sarif = $$"""
            { "runs": [{ "results": [{ "ruleId": "R-SNIP", "level": "warning", "message": { "text": "m" }, "locations": [{ "physicalLocation": { "artifactLocation": { "uri": "main.tf" }, "region": { "startLine": {{startLine}}, "endLine": {{endLine}} } } }] }] }] }
            """;

            NormalizedFinding finding = Assert.Single(
                SarifNormalizer.Normalize([new RawScannerOutput("tflint", sarif)], tempDir.FullName));
            string[] lines = finding.CodeSnippet.Split('\n');

            Assert.Equal(expectedCount, lines.Length);
            Assert.StartsWith($"{expectedFirst.ToString().PadLeft(expectedLast.ToString().Length)} |", lines[0]);
            Assert.StartsWith($"{expectedLast} |", lines[^1]);
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }

    [Fact]
    public async Task R007_DryRunCli_RendersNormalizedFindingsWithoutApiKeyAndAppliesExitGate()
    {
        DirectoryInfo tempDir = TestFixtures.CreateTempTerraformDir("wpe-s003-", 10);
        try
        {
            var orchestrator = TestFixtures.CreateSingleFindingOrchestrator();
            using var stdout = new StringWriter();
            using var stderr = new StringWriter();

            int exit = await CliApp.RunAsync(
                ["analyze", tempDir.FullName, "--dry-run", "--fail-on", "high"],
                stdout,
                stderr,
                orchestrator,
                getEnvironmentVariable: _ => null);

            Assert.Equal(1, exit);
            Assert.Equal(string.Empty, stderr.ToString());
            Assert.Contains("AVD-AWS-0086", stdout.ToString());
        }
        finally
        {
            tempDir.Delete(recursive: true);
        }
    }
}
