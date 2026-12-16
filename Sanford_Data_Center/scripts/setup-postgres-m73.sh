#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

readonly COMPONENT="setup-postgres-m73"
readonly IPV4_REGEX='^([0-9]{1,3}\.){3}[0-9]{1,3}$'
readonly CIDR_REGEX='^([0-9]{1,3}\.){3}[0-9]{1,3}/([0-9]|[12][0-9]|3[0-2])$'
readonly IDENT_REGEX='^[a-z_][a-z0-9_]{0,62}$'
readonly HBA_MARKER="# managed-by: sanford-data-center"

validate_inputs() {
  if [[ "${EUID}" -ne 0 ]]; then
    log_json "error" "${COMPONENT}" "must run as root on M73 #1"
    return 1
  fi
  require_cmd "${COMPONENT}" apt-get systemctl runuser
  load_env_file "${COMPONENT}" "${ENV_FILE:-${SCRIPT_DIR}/../.env}"
  require_env "${COMPONENT}" POSTGRES_HOST_IP K3S_VM_CIDR POSTGRES_APP_DB POSTGRES_APP_USER POSTGRES_APP_PASSWORD

  if [[ ! "${POSTGRES_HOST_IP}" =~ ${IPV4_REGEX} ]]; then
    log_json "error" "${COMPONENT}" "invalid POSTGRES_HOST_IP: ${POSTGRES_HOST_IP}"
    return 1
  fi
  if [[ ! "${K3S_VM_CIDR}" =~ ${CIDR_REGEX} ]]; then
    log_json "error" "${COMPONENT}" "invalid K3S_VM_CIDR: ${K3S_VM_CIDR}"
    return 1
  fi
  local ident
  for ident in "${POSTGRES_APP_DB}" "${POSTGRES_APP_USER}"; do
    if [[ ! "${ident}" =~ ${IDENT_REGEX} ]]; then
      log_json "error" "${COMPONENT}" "invalid SQL identifier: ${ident}"
      return 1
    fi
  done
}

ensure_postgres_installed() {
  if ! command -v psql >/dev/null 2>&1; then
    log_json "info" "${COMPONENT}" "installing postgresql package"
    apt-get -o Acquire::http::Timeout=30 update
    DEBIAN_FRONTEND=noninteractive apt-get -o Acquire::http::Timeout=30 install -y postgresql
  fi
  systemctl enable --now postgresql.service
}

detect_pg_main_dir() {
  local main_dir
  main_dir="$(find /etc/postgresql -mindepth 2 -maxdepth 2 -type d -name main 2>/dev/null | sort -V | tail -n 1)"
  if [[ -z "${main_dir}" ]]; then
    log_json "error" "${COMPONENT}" "unable to locate /etc/postgresql/<ver>/main"
    return 1
  fi
  printf '%s\n' "${main_dir}"
}

configure_postgres() {
  local main_dir conf_file hba_file tmp_conf tmp_hba changed=0
  main_dir="$(detect_pg_main_dir)"
  conf_file="${main_dir}/conf.d/99-sanford.conf"
  hba_file="${main_dir}/pg_hba.conf"

  install -d -m 0755 -o postgres -g postgres "${main_dir}/conf.d"
  tmp_conf="$(mktemp)"
  cat > "${tmp_conf}" <<EOF
listen_addresses = 'localhost,${POSTGRES_HOST_IP}'
port = 5432
password_encryption = scram-sha-256
shared_buffers = 4GB
effective_cache_size = 12GB
work_mem = 16MB
maintenance_work_mem = 512MB
max_connections = 100
log_line_prefix = '%m [%p] %u@%d %h '
EOF
  if [[ ! -f "${conf_file}" ]] || ! cmp -s "${tmp_conf}" "${conf_file}"; then
    install -m 0644 -o postgres -g postgres "${tmp_conf}" "${conf_file}"
    changed=1
  fi
  rm -f "${tmp_conf}"

  tmp_hba="$(mktemp)"
  grep -v "${HBA_MARKER}" "${hba_file}" > "${tmp_hba}" || true
  printf 'host all all %s scram-sha-256 %s\n' "${K3S_VM_CIDR}" "${HBA_MARKER}" >> "${tmp_hba}"
  if ! cmp -s "${tmp_hba}" "${hba_file}"; then
    install -m 0640 -o postgres -g postgres "${tmp_hba}" "${hba_file}"
    changed=1
  fi
  rm -f "${tmp_hba}"

  if [[ "${changed}" -eq 1 ]]; then
    systemctl restart postgresql.service
  fi
  pg_isready -h "${POSTGRES_HOST_IP}" -p 5432 -t 10 >/dev/null
}

provision_app_database() {
  runuser -u postgres -- psql -v ON_ERROR_STOP=1 \
    -v app_user="${POSTGRES_APP_USER}" \
    -v app_db="${POSTGRES_APP_DB}" \
    -v app_pass="${POSTGRES_APP_PASSWORD}" <<'SQL'
SELECT format('CREATE ROLE %I WITH LOGIN PASSWORD %L', :'app_user', :'app_pass')
WHERE NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = :'app_user')\gexec
SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', :'app_user', :'app_pass')\gexec
SELECT format('CREATE DATABASE %I OWNER %I', :'app_db', :'app_user')
WHERE NOT EXISTS (SELECT 1 FROM pg_database WHERE datname = :'app_db')\gexec
SQL
}

verify_postgres_local() {
  local result
  result="$(PGPASSWORD="${POSTGRES_APP_PASSWORD}" PGCONNECT_TIMEOUT=10 \
    psql -h "${POSTGRES_HOST_IP}" -p 5432 \
    -U "${POSTGRES_APP_USER}" -d "${POSTGRES_APP_DB}" -tAc "SELECT 1;")"
  if [[ "${result}" != "1" ]]; then
    log_json "error" "${COMPONENT}" "local SELECT 1 check failed (got: ${result})"
    return 1
  fi
  log_json "info" "${COMPONENT}" "Postgres ready at ${POSTGRES_HOST_IP}:5432 allowing ${K3S_VM_CIDR}"
}

main() {
  validate_inputs
  ensure_postgres_installed
  configure_postgres
  provision_app_database
  verify_postgres_local
}

main "$@"
