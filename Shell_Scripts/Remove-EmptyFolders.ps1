# ============================================================
#  Remove-EmptyFolders.ps1
#  Recursively deletes all empty folders under a target path.
#  Supports -WhatIf (dry run) and writes a log file.
# ============================================================

[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)][string] $TargetPath,
    [string]  $LogFile  = ".\RemoveEmptyFolders_$(Get-Date -f 'yyyyMMdd_HHmmss').log"
)

# ── helpers ──────────────────────────────────────────────────
function Write-Log {
    param([string]$Msg, [string]$Level = "INFO")
    $line = "[$(Get-Date -f 'yyyy-MM-dd HH:mm:ss')] [$Level] $Msg"
    Add-Content -LiteralPath $LogFile -Value $line -WhatIf:$false
    switch ($Level) {
        "WARN"  { Write-Host $line -ForegroundColor Yellow }
        "ERROR" { Write-Host $line -ForegroundColor Red    }
        default { Write-Host $line }
    }
}

# ── validate ─────────────────────────────────────────────────
if (-not (Test-Path -LiteralPath $TargetPath)) {
    Write-Error "TargetPath '$TargetPath' does not exist."
    exit 1
}

Write-Log "=== Remove-EmptyFolders START ==="
Write-Log "Target : $TargetPath"
Write-Log "WhatIf : $([bool]$WhatIfPreference)"

$removed = 0
$errors  = 0

# Keep looping until no more empty folders are found.
# One pass can expose newly-emptied parents, so we iterate.
do {
    $emptied = 0

    # Deepest first (bottom-up) so parents are checked after children.
    $folders = Get-ChildItem -LiteralPath $TargetPath -Recurse -Directory |
               Sort-Object { $_.FullName.Length } -Descending

    foreach ($folder in $folders) {
        try {
            $children = @(Get-ChildItem -LiteralPath $folder.FullName -Force -ErrorAction Stop)
        } catch {
            # A folder that cannot be listed is not known to be empty
            Write-Log "Skipped (cannot list) '$($folder.FullName)': $_" "WARN"
            continue
        }
        if ($children.Count -gt 0) { continue }

        if ($WhatIfPreference) {
            Write-Log "[WHATIF] Would delete empty folder: $($folder.FullName)"
        } elseif ($PSCmdlet.ShouldProcess($folder.FullName, 'Delete empty folder')) {
            try {
                # Directory.Delete refuses a folder that has anything in it
                $folder.Attributes = 'Directory'
                [System.IO.Directory]::Delete($folder.FullName)
                Write-Log "Deleted: $($folder.FullName)"
                $removed++
                $emptied++
            } catch {
                Write-Log "Failed to delete '$($folder.FullName)': $_" "ERROR"
                $errors++
            }
        }
    }
} while ($emptied -gt 0)

Write-Log "=== SUMMARY: Removed=$removed  Errors=$errors ==="
Write-Log "=== Remove-EmptyFolders END ==="
