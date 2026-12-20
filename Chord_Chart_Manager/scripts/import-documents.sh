#!/usr/bin/env bash
# Import every .docx in pipeline/docs: parse, preview, and (with --apply) back up,
# load and enrich in one run. New songs are added and enriched; songs already in the
# library are left exactly as they are, because the library is the record of them.
# Without --apply nothing in the database changes.
#   --update-existing      also update songs already in the library where their document
#                          changed (see docs/UPDATE_PLAN.md), and enrich every song of
#                          the documents, as imports did before
#   --take-document 12,45  with --update-existing, settle conflicts for those song IDs
#                          in the document's favor
#   --add-held             add songs held back as possible renames instead of holding them
#   --record-baseline      one time: record what the originally loaded documents say for
#                          songs already in the library; changes no song, runs no enrichment
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd)"
APP="$ROOT/app"
host_path(){ if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s\n' "$1"; fi; }
COMPOSE=(docker compose --project-directory "$(host_path "$APP")" -f "$(host_path "$APP/docker-compose.yml")")
pipeline(){ MSYS_NO_PATHCONV=1 "${COMPOSE[@]}" --profile pipeline run --rm pipeline "$@"; }
APPLY=0
RECORD=0
LOAD_OPTIONS=()
while (($#)); do case "$1" in
  --apply) APPLY=1; shift;;
  --add-held) LOAD_OPTIONS+=(--add-held); shift;;
  --update-existing) LOAD_OPTIONS+=(--update-existing); shift;;
  --record-baseline) RECORD=1; LOAD_OPTIONS+=(--record-baseline); shift;;
  --take-document) [[ $# -ge 2 ]] || { echo 'usage: --take-document ID[,ID...]' >&2; exit 2; }
    LOAD_OPTIONS+=(--take-document "$2"); shift 2;;
  *) echo 'usage: import-documents.sh [--apply] [--update-existing] [--take-document IDS] [--add-held] [--record-baseline]' >&2; exit 2;;
esac; done

"${COMPOSE[@]}" --profile pipeline build pipeline
pipeline python batch_parse.py docs -o parsed_out --per-doc
echo 'Review pipeline/parsed_out/report.json against the source documents.'
pipeline python load_songs.py parsed_out/songs.json --dry-run ${LOAD_OPTIONS[@]+"${LOAD_OPTIONS[@]}"}

if ((APPLY == 0)); then
  echo
  echo 'Preview only; the database was not changed. Review the output above, then rerun with --apply.'
  exit 0
fi

echo
echo 'Sync every device first (Settings shows 0 pending): an import and enrichment change songs, and a queued tablet edit to the same song is replaced by the server copy.'
"$SCRIPT_DIR/backup.sh"
if ((RECORD == 1)); then
  pipeline python load_songs.py parsed_out/songs.json ${LOAD_OPTIONS[@]+"${LOAD_OPTIONS[@]}"}
else
  pipeline python load_songs.py parsed_out/songs.json --enrich ${LOAD_OPTIONS[@]+"${LOAD_OPTIONS[@]}"}
fi
