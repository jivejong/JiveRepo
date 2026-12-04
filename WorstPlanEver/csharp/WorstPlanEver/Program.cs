using WorstPlanEver.Cli;
using WorstPlanEver.Rendering;
using WorstPlanEver.Scanners;

var orchestrator = new ScannerOrchestrator(new PathScannerLocator(), new ProcessRunner());
var dryRunRenderer = new DryRunRenderer();
var reportRenderer = new ReportRenderer();
return await CliApp.RunAsync(args, Console.Out, Console.Error, orchestrator, dryRunRenderer, reportRenderer: reportRenderer);
