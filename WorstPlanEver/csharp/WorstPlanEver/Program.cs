using WorstPlanEver.Cli;
using WorstPlanEver.Rendering;
using WorstPlanEver.Scanners;

var orchestrator = new ScannerOrchestrator(new PathScannerLocator(), new ProcessRunner());
var dryRunRenderer = new DryRunRenderer();
return await CliApp.RunAsync(args, Console.Out, Console.Error, orchestrator, dryRunRenderer);
