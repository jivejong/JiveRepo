using WorstPlanEver.Cli;
using WorstPlanEver.Scanners;

var orchestrator = new ScannerOrchestrator(new PathScannerLocator(), new ProcessRunner());
return await CliApp.RunAsync(args, Console.Out, Console.Error, orchestrator);
