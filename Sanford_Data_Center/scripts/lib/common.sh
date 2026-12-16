#!/usr/bin/env bash
# Shared logging, boundary validation, and env loading helpers.

log_json() {
  local level="$1"
  local component="$2"
  local message="$3"
  local ts
  ts="$(date -u +"%Y-%m-%dT%H:%M:%SZ")"
  message="${message//\\/\\\\}"
  message="${message//\"/\\\"}"
  message="${message//$'\n'/ }"
  message="${message//$'\r'/}"
  printf '{"ts":"%s","level":"%s","component":"%s","msg":"%s"}\n' \
    "${ts}" "${level}" "${component}" "${message}" >&2
}

require_cmd() {
  local component="$1"
  shift
  local cmd
  for cmd in "$@"; do
    if ! command -v "${cmd}" >/dev/null 2>&1; then
      log_json "error" "${component}" "missing required command: ${cmd}"
      return 1
    fi
  done
}

require_env() {
  local component="$1"
  shift
  local var val
  for var in "$@"; do
    val="${!var-}"
    if [[ -z "${val}" || "${val}" == CHANGE_ME_* ]]; then
      log_json "error" "${component}" "missing or placeholder env var: ${var}"
      return 1
    fi
  done
}

load_env_file() {
  local component="$1"
  local env_path="$2"
  if [[ ! -r "${env_path}" ]]; then
    log_json "error" "${component}" "cannot read env file: ${env_path}"
    return 1
  fi
  local line key val
  while IFS= read -r line || [[ -n "${line}" ]]; do
    line="${line%$'\r'}"
    [[ -z "${line}" || "${line}" =~ ^[[:space:]]*# ]] && continue
    if [[ ! "${line}" =~ ^([A-Za-z_][A-Za-z0-9_]*)=(.*)$ ]]; then
      log_json "error" "${component}" "malformed line in env file: ${env_path}"
      return 1
    fi
    key="${BASH_REMATCH[1]}"
    val="${BASH_REMATCH[2]}"
    if [[ "${val}" =~ ^\"(.*)\"$ || "${val}" =~ ^\'(.*)\'$ ]]; then
      val="${BASH_REMATCH[1]}"
    fi
    if [[ -z "${!key+x}" ]]; then
      export "${key}=${val}"
    fi
  done < "${env_path}"
}
