#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

readonly COMPONENT="setup-k3s-node"
readonly K3S_CONFIG_DIR="/etc/rancher/k3s"
readonly K3S_CONFIG_FILE="${K3S_CONFIG_DIR}/config.yaml"
readonly K3S_INSTALL_URL="https://get.k3s.io"
readonly NS_MANIFEST="${SCRIPT_DIR}/../k8s/namespaces/apps.yaml"

INSTALLER_TMP=""
CONFIG_CHANGED=0

cleanup() {
  if [[ -n "${INSTALLER_TMP}" && -f "${INSTALLER_TMP}" ]]; then
    rm -f "${INSTALLER_TMP}"
  fi
}
trap cleanup EXIT

validate_inputs() {
  if [[ "${EUID}" -ne 0 ]]; then
    log_json "error" "${COMPONENT}" "must run as root inside the K3s VM"
    return 1
  fi
  require_cmd "${COMPONENT}" curl systemctl
  if [[ ! -r "${NS_MANIFEST}" ]]; then
    log_json "error" "${COMPONENT}" "missing namespace manifest: ${NS_MANIFEST}"
    return 1
  fi
}

write_k3s_config() {
  install -d -m 0755 "${K3S_CONFIG_DIR}"
  local tmp_cfg
  tmp_cfg="$(mktemp "${K3S_CONFIG_DIR}/.config.XXXXXX")"
  cat > "${tmp_cfg}" <<'EOF'
write-kubeconfig-mode: "0600"
kubelet-arg:
  - "kube-reserved=memory=512Mi"
EOF
  chmod 0600 "${tmp_cfg}"

  if [[ -f "${K3S_CONFIG_FILE}" ]] && cmp -s "${tmp_cfg}" "${K3S_CONFIG_FILE}"; then
    rm -f "${tmp_cfg}"
    CONFIG_CHANGED=0
    return 0
  fi

  mv "${tmp_cfg}" "${K3S_CONFIG_FILE}"
  CONFIG_CHANGED=1
}

install_or_reconcile_k3s() {
  if [[ ! -x /usr/local/bin/k3s ]]; then
    INSTALLER_TMP="$(mktemp)"
    log_json "info" "${COMPONENT}" "downloading K3s installer"
    curl --fail --silent --show-error --location \
      --connect-timeout 15 --max-time 180 -o "${INSTALLER_TMP}" "${K3S_INSTALL_URL}"
    sh "${INSTALLER_TMP}" server
    return 0
  fi

  if [[ "${CONFIG_CHANGED}" -eq 1 ]]; then
    log_json "info" "${COMPONENT}" "restarting k3s.service to apply updated config.yaml"
    systemctl restart k3s.service
  fi
}

wait_and_apply_apps_ns() {
  k3s kubectl wait --for=condition=Ready node --all --timeout=120s
  k3s kubectl apply -f "${NS_MANIFEST}"
  local node_summary
  node_summary="$(k3s kubectl get nodes -o jsonpath='{range .items[*]}{.metadata.name} allocatable={.status.allocatable.memory}{"\n"}{end}')"
  log_json "info" "${COMPONENT}" "K3s ready and apps namespace applied: ${node_summary}"
}

main() {
  validate_inputs
  write_k3s_config
  install_or_reconcile_k3s
  wait_and_apply_apps_ns
}

main "$@"
