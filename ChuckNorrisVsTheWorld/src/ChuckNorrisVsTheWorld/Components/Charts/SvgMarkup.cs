using System.Globalization;
using System.Net;
using Microsoft.AspNetCore.Components;

namespace ChuckNorrisVsTheWorld.Components.Charts;

public static class SvgMarkup
{
    public static string FormatNumber(double value) => value.ToString("F1", CultureInfo.InvariantCulture);

    public static MarkupString SvgText(double x, double y, string cssClass, object value, string textAnchor = "middle") =>
        new($"<text x=\"{FormatNumber(x)}\" y=\"{FormatNumber(y)}\" text-anchor=\"{textAnchor}\" class=\"{cssClass}\">{WebUtility.HtmlEncode(value.ToString())}</text>");
}
