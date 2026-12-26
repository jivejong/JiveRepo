# Shell Scripts

Small scripts for backups, cleanup and the other chores nobody volunteers for.

## Contents

- [Description](#description)
- [Design](#design)
- [Quick start](#quick-start)
- [Requirements](#requirements)
- [Configuration](#configuration)
- [Usage](#usage)
- [Layout](#layout)
- [Skills and technologies demonstrated](#skills-and-technologies-demonstrated)
- [Notes](#notes)
- [Attribution](#attribution)

## Description

Bash scripts for backups, database operations and screening text before an AI reads it, plus PowerShell scripts for Windows storage analysis and cleanup. Each script stands alone and keeps its scope narrow.

## Design

- **Duplicates are moved, not deleted.** The duplicate tools match file contents by hash and set extra copies aside for you to review.
- **You can preview.** Every cleanup script accepts `-WhatIf`.
- **Passwords stay off the command line.** `db_orchestrator.sh` runs the same create, read, update and delete workflow on Oracle, Teradata and SQL Server.
- **The AI parts are modest.** `scan_injections.sh` is pattern matching before ingestion, and `dir-lens.ps1` asks a local Ollama model to review a folder.

## Quick start

Screen a folder of text files, on Linux or macOS:

```bash
chmod +x *.sh
./scan_injections.sh ./incoming ./quarantine
```

Preview a duplicate cleanup, on Windows:

```powershell
.\Move-DuplicateFiles.ps1 -SourcePath 'D:\Photos' -QuarantinePath 'D:\Quarantine' -WhatIf
```

If Windows refuses to run a downloaded script, review it and then run `Unblock-File` on it.

## Requirements

| Scripts | Requirements |
| --- | --- |
| Bash | Bash and standard Unix tools (`tar`, `gzip`, `find`, `grep`, `realpath`) |
| `wordle.sh` | Bash 4 or later, which the Bash shipped with macOS is not |
| `db_orchestrator.sh` | The client for your engine: SQL\*Plus, BTEQ or `sqlcmd` |
| PowerShell | Windows PowerShell 5.1 or later |
| `dir-lens.ps1` | [Ollama](https://ollama.com/) running, with a local model |

## Configuration

### Database credentials

`db_orchestrator.sh` reads `~/.db_credentials.env`, or the file given by `--config`. The file must have permission `600` or `400`. Bash sources it, so use plain `KEY=value` lines, and include only your engine's variables.

```bash
# chmod 600 ~/.db_credentials.env
ORACLE_USER=...
ORACLE_PASS=...
ORACLE_TNS=...

TERADATA_TDP=...
TERADATA_USER=...
TERADATA_PASS=...

SQLSERVER_HOST=...
SQLSERVER_USER=...
SQLSERVER_DB=...
SQLCMDPASSWORD=...
```

Do not commit credential files or quarantined data. The `.gitignore` in this folder excludes `logins/` and `.logins/`, but keeping secrets outside the repository is safer.

### Other settings

| Setting | Default | How to change it |
| --- | --- | --- |
| Ollama model | `llama3.2` | `-Model` or `OLLAMA_MODEL` |
| Ollama address | `http://localhost:11434` | `-OllamaHost` or `OLLAMA_HOST` |
| Backup retention | 3 days | Third argument of `rolling_backup.sh` |
| Injection patterns | A built-in list | The `PATTERNS` array in `scan_injections.sh` |

## Usage

### Bash

| Script | Purpose |
| --- | --- |
| `db_orchestrator.sh` | Creates, reads, updates and deletes rows in an `app_users` table |
| `rolling_backup.sh` | Makes a verified `.tar.gz` backup and prunes expired ones |
| `scan_injections.sh` | Moves text files that match prompt-injection patterns to quarantine |
| `wordle.sh` | A Wordle-style game for the terminal |

```bash
./db_orchestrator.sh -e oracle -a read -i 101
./rolling_backup.sh /var/www/site /mnt/backups 7
./scan_injections.sh ./incoming ./quarantine
./wordle.sh
```

#### Database orchestrator

```text
./db_orchestrator.sh -e <teradata|oracle|sqlserver> -a <create|read|update|delete> [options]
```

| Option | Meaning |
| --- | --- |
| `-i <id>` | Numeric ID; required for update and delete, optional filter for read |
| `-u <username>` | Required for create; optional for update |
| `-m <email>` | Required for create; optional for update |
| `--config <path>` | Credentials file |

The table is `app_users (id, username, email)`. Oracle and Teradata credentials go through standard input, and `sqlcmd` reads `SQLCMDPASSWORD` from the environment.

**Warning:** usernames and email addresses are inserted into the SQL as typed. This is a tool for a trusted operator, not something to put behind a public API.

#### Rolling backup

Old archives are pruned only after the new one passes `gzip -t`. Pruning matches on the source folder's name, so give two folders with the same name separate backup directories. Try your retention setting somewhere harmless first.

#### Injection scanner

It scans `.txt`, `.md`, `.json`, `.csv` and `.log` files in the input folder and one level of subfolders. The quarantine folder defaults to `./quarantine`, and a name clash gets a number instead of overwriting.

| Exit code | Meaning |
| --- | --- |
| 0 | Nothing suspicious |
| 1 | Bad arguments, or a file could not be read |
| 2 | Files were quarantined |

**Warning:** this is pattern-based triage, not a complete defense against prompt injection. Review flagged files before discarding them.

### PowerShell cleanup

**Warning:** run every cleanup with `-WhatIf` first, read the output, and only then run it for real. Keep quarantine folders outside the folder you are scanning.

| Script | Looks for | Keeps | Extra copies go |
| --- | --- | --- | --- |
| `Move-DuplicateFiles.ps1` | Identical files (size and SHA-256) | The deepest copy | To quarantine, keeping relative paths |
| `Remove-DuplicateFiles_all.ps1` | Identical files (size and SHA-256) | The shallowest copy | To quarantine, keeping relative paths |
| `Remove-DuplicateFiles.ps1` | Files in folder A that also exist in folder B | Folder B | From A to quarantine |
| `Remove-DuplicateFolders.ps1` | Folders with the same name and contents | The shortest path | To quarantine |
| `DeDupeArchive.ps1` | Identical files (MD5) | The deepest copy | To one flat folder |
| `Remove-EmptyFolders.ps1` | Empty folders, bottom up | Nothing | **Deleted, not quarantined** |

```powershell
.\Move-DuplicateFiles.ps1 -SourcePath 'D:\Photos' -QuarantinePath 'D:\Quarantine' -WhatIf
.\Remove-DuplicateFiles_all.ps1 -TargetPath 'D:\Media' -QuarantinePath 'D:\Quarantine' -WhatIf
.\Remove-DuplicateFiles.ps1 -FolderA 'D:\Inbox' -FolderB 'D:\Master' -QuarantinePath 'D:\Quarantine' -WhatIf
.\Remove-DuplicateFolders.ps1 -TargetPath 'D:\Projects' -QuarantinePath 'D:\Quarantine' -WhatIf
.\DeDupeArchive.ps1 -AnalyzePath 'D:\Archive' -DuplicatesPath 'D:\Dupes' -WhatIf
.\Remove-EmptyFolders.ps1 -TargetPath 'D:\Archive' -WhatIf
```

- `Remove-DuplicateFiles.ps1` refuses to run if A and B are the same folder or one contains the other.
- `Remove-DuplicateFiles_all.ps1` also logs how similar the file names are. Names do not affect the match.
- `Remove-DuplicateFolders.ps1` treats empty folders with the same name as duplicates.
- All but `DeDupeArchive.ps1` write a timestamped log to the current directory, so run them from a writable place. `Move-DuplicateFiles.ps1` has no `-LogFile` option; the other logging scripts do.
- Hashing reads whole files and can take a long time on large or remote volumes.

### Directory audit

```powershell
.\dir-lens.ps1 -Path 'C:\Users\me\Downloads'
```

It collects sizes, extensions and the five largest files, then asks the model for cleanup suggestions. It downloads the model first if you don't have it. The request includes folder and file paths, so it stays on your machine only if the Ollama address is local.

## Layout

```text
Shell_Scripts/
├── db_orchestrator.sh
├── rolling_backup.sh
├── scan_injections.sh
├── wordle.sh
├── dir-lens.ps1
├── DeDupeArchive.ps1
├── Move-DuplicateFiles.ps1
├── Remove-DuplicateFiles.ps1
├── Remove-DuplicateFiles_all.ps1
├── Remove-DuplicateFolders.ps1
├── Remove-EmptyFolders.ps1
├── license
└── README.md
```

## Skills and technologies demonstrated

- Bash: argument handling, exit codes, strict mode and safe file handling.
- PowerShell: `SupportsShouldProcess`, content hashing and logging.
- Database clients for Oracle, Teradata and SQL Server.
- Calling a local LLM through Ollama's HTTP API.

## Notes

- The Bash scripts other than `wordle.sh` use `set -euo pipefail`.
- Check the log or console output before you delete a quarantine folder.

## Attribution

Released under the [MIT License](license), Copyright (c) 2026 Jong Lee.
