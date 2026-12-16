#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

readonly COMPONENT="verify-s001"
readonly SMOKE_NS="apps"
readonly SMOKE_POD="s001-pg-smoke"
readonly SMOKE_SECRET="s001-pg-smoke-creds"

ENV_TMP=""
cleanup() {
  if [[ -n "${ENV_TMP}" && -f "${ENV_TMP}" ]]; then
    rm -f "${ENV_TMP}"
  fi
  if command -v kubectl >/dev/null 2>&1; then
    kubectl delete pod "${SMOKE_POD}" -n "${SMOKE_NS}" --ignore-not-found >/dev/null 2>&1 || true
    kubectl delete secret "${SMOKE_SECRET}" -n "${SMOKE_NS}" --ignore-not-found >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

check_repo_secrets() {
  local repo_root
  repo_root="$(git -C "${SCRIPT_DIR}" rev-parse --show-toplevel)"
  gitleaks detect --source "${repo_root}" --redact
  log_json "info" "${COMPONENT}" "gitleaks detect passed"
}

check_k3s_node() {
  local ready_status alloc_mem
  ready_status="$(kubectl get nodes -o jsonpath='{.items[0].status.conditions[?(@.type=="Ready")].status}')"
  alloc_mem="$(kubectl get nodes -o jsonpath='{.items[0].status.allocatable.memory}')"
  if [[ "${ready_status}" != "True" ]]; then
    log_json "error" "${COMPONENT}" "K3s node is not Ready (status=${ready_status})"
    return 1
  fi
  log_json "info" "${COMPONENT}" "K3s node Ready with allocatable memory=${alloc_mem}"
}

check_postgres_from_apps() {
  ENV_TMP="$(mktemp)"
  chmod 0600 "${ENV_TMP}"
  printf 'PGPASSWORD=%s\n' "${POSTGRES_APP_PASSWORD}" > "${ENV_TMP}"

  kubectl delete secret "${SMOKE_SECRET}" -n "${SMOKE_NS}" --ignore-not-found >/dev/null
  kubectl create secret generic "${SMOKE_SECRET}" -n "${SMOKE_NS}" --from-env-file="${ENV_TMP}" >/dev/null

  local overrides result
  overrides="$(cat <<JSON
{
  "spec": {
    "containers": [{
      "name": "${SMOKE_POD}",
      "image": "postgres:16-alpine",
      "command": ["psql", "-h", "${POSTGRES_HOST_IP}", "-p", "5432", "-U", "${POSTGRES_APP_USER}", "-d", "${POSTGRES_APP_DB}", "-tAc", "SELECT 1;"],
      "env": [
        {"name": "PGCONNECT_TIMEOUT", "value": "10"},
        {"name": "PGPASSWORD", "valueFrom": {"secretKeyRef": {"name": "${SMOKE_SECRET}", "key": "PGPASSWORD"}}}
      ]
    }]
  }
}
JSON
)"

  result="$(kubectl run "${SMOKE_POD}" -n "${SMOKE_NS}" --rm -i --restart=Never \
    --image=postgres:16-alpine --wait --timeout=120s --overrides="${overrides}" | tr -d '[:space:]')"
  if [[ "${result}" != "1" ]]; then
    log_json "error" "${COMPONENT}" "Postgres smoke pod returned '${result}', expected '1'"
    return 1
  fi
  log_json "info" "${COMPONENT}" "apps -> M73 #1 Postgres SELECT 1 verified"
}

main() {
  require_cmd "${COMPONENT}" git gitleaks kubectl
  load_env_file "${COMPONENT}" "${ENV_FILE:-${SCRIPT_DIR}/../.env}"
  require_env "${COMPONENT}" POSTGRES_HOST_IP POSTGRES_APP_DB POSTGRES_APP_USER POSTGRES_APP_PASSWORD
  if [[ -z "${KUBECONFIG:-}" && -r "${SCRIPT_DIR}/../kubeconfig" ]]; then
    export KUBECONFIG="${SCRIPT_DIR}/../kubeconfig"
  fi
  check_repo_secrets
  check_k3s_node
  check_postgres_from_apps
}

main "$@"
