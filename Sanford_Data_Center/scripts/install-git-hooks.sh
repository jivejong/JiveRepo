#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

readonly COMPONENT="install-git-hooks"

install_hook() {
  local hook_name="$1"
  local hooks_dir="$2"
  local repo_root="$3"
  local target="${hooks_dir}/${hook_name}"
  local source_hook="${repo_root}/Sanford_Data_Center/scripts/hooks/${hook_name}"

  if [[ ! -f "${source_hook}" ]]; then
    log_json "error" "${COMPONENT}" "missing hook source: ${source_hook}"
    return 1
  fi
  chmod 0755 "${source_hook}"

  if [[ -e "${target}" ]] && ! grep -q "# managed-by: sanford-data-center" "${target}"; then
    mv "${target}" "${target}.prev"
  fi

  cat > "${target}" <<EOF
#!/usr/bin/env bash
# managed-by: sanford-data-center
set -euo pipefail
stdin_tmp="\$(mktemp)"
trap 'rm -f "\${stdin_tmp}"' EXIT
if [[ ! -t 0 ]]; then
  cat > "\${stdin_tmp}"
fi
if [[ -x "${target}.prev" ]]; then
  "${target}.prev" "\$@" < "\${stdin_tmp}"
fi
exec "${source_hook}" "\$@" < "\${stdin_tmp}"
EOF
  chmod 0755 "${target}"
}

main() {
  require_cmd "${COMPONENT}" git gitleaks
  local repo_root hooks_dir
  repo_root="$(git rev-parse --show-toplevel)"
  hooks_dir="$(git rev-parse --git-path hooks)"
  mkdir -p "${hooks_dir}"
  install_hook "pre-commit" "${hooks_dir}" "${repo_root}"
  install_hook "pre-push" "${hooks_dir}" "${repo_root}"
  log_json "info" "${COMPONENT}" "installed pre-commit and pre-push gitleaks hooks in ${hooks_dir}"
}

main "$@"
