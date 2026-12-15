using SuperHeroOps.Core.Reports;
using Xunit;

namespace SuperHeroOps.Core.Tests;

public class HeroReportDisclaimerTests
{
    [Theory]
    [InlineData("Batman would likely reduce burglary calls.", "Batman would likely reduce burglary calls.\n\n" + HeroReportDisclaimer.Text)]
    [InlineData("", HeroReportDisclaimer.Text)]
    [InlineData("   ", HeroReportDisclaimer.Text)]
    [InlineData(null, HeroReportDisclaimer.Text)]
    public void AppendTo_R006_EndsEveryNarrativeWithDisclaimer(string? narrative, string expected)
    {
        Assert.Equal(expected, HeroReportDisclaimer.AppendTo(narrative!));
    }
}
