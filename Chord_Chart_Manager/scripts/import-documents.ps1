param(
    [switch]$Apply,
    [switch]$AddHeld,
    [switch]$UpdateExisting,
    [switch]$RecordBaseline,
    [int[]]$TakeDocument = @()
)
# Import every .docx in pipeline/docs: parse, preview, and (with -Apply) back up,
# load and enrich in one run. New songs are added and enriched; songs already in the
# library are left exactly as they are, because the library is the record of them.
# Without -Apply nothing in the database changes.
#   -UpdateExisting      also update songs already in the library where their document
#                        changed (see docs/UPDATE_PLAN.md), and enrich every song of
#                        the documents, as imports did before
#   -TakeDocument 12,45  with -UpdateExisting, settle conflicts for those song IDs
#                        in the document's favor
#   -AddHeld             add songs held back as possible renames instead of holding them
#   -RecordBaseline      one time: record what the originally loaded documents say for
#                        songs already in the library; changes no song, runs no enrichment
$ErrorActionPreference = 'Stop'
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Split-Path -Parent $scriptDir
$app = Join-Path $root 'app'
$compose = @('--project-directory', $app, '-f', (Join-Path $app 'docker-compose.yml'))
function Invoke-Docker([string[]]$DockerArgs) {
    & docker @DockerArgs
    if ($LASTEXITCODE -ne 0) { throw "docker command failed ($LASTEXITCODE)" }
}
function Invoke-Pipeline([string[]]$PipelineArgs) {
    Invoke-Docker (@('compose') + $compose + @('--profile', 'pipeline', 'run', '--rm', 'pipeline') + $PipelineArgs)
}

$loadOptions = @()
if ($AddHeld) { $loadOptions += '--add-held' }
if ($UpdateExisting) { $loadOptions += '--update-existing' }
if ($RecordBaseline) { $loadOptions += '--record-baseline' }
if ($TakeDocument.Count -gt 0) { $loadOptions += @('--take-document', ($TakeDocument -join ',')) }

Invoke-Docker (@('compose') + $compose + @('--profile', 'pipeline', 'build', 'pipeline'))
Invoke-Pipeline @('python', 'batch_parse.py', 'docs', '-o', 'parsed_out', '--per-doc')
Write-Output 'Review pipeline/parsed_out/report.json against the source documents.'
Invoke-Pipeline (@('python', 'load_songs.py', 'parsed_out/songs.json', '--dry-run') + $loadOptions)

if (-not $Apply) {
    Write-Output ''
    Write-Output 'Preview only; the database was not changed. Review the output above, then rerun with -Apply.'
    return
}

Write-Output ''
Write-Output 'Sync every device first (Settings shows 0 pending): an import and enrichment change songs, and a queued tablet edit to the same song is replaced by the server copy.'
& (Join-Path $scriptDir 'backup.ps1')  # throws on failure, so nothing is loaded without a backup
if ($RecordBaseline) {
    Invoke-Pipeline (@('python', 'load_songs.py', 'parsed_out/songs.json') + $loadOptions)
} else {
    Invoke-Pipeline (@('python', 'load_songs.py', 'parsed_out/songs.json', '--enrich') + $loadOptions)
}
