#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

readonly COMPONENT="setup-proxmox-k3s-vm"
readonly VM_ID=100
readonly VM_NAME="sanford-k3s"
readonly VM_MEMORY_MIB=31232
readonly VM_DISK_SIZE="120G"
readonly VM_STORAGE="local-lvm"
readonly VM_BRIDGE="vmbr0"
readonly VM_USER="sanford"
readonly IMAGE_FILE="debian-12-genericcloud-amd64.qcow2"
readonly IMAGE_URL="https://cloud.debian.org/images/cloud/bookworm/latest/${IMAGE_FILE}"
readonly SHA512_URL="https://cloud.debian.org/images/cloud/bookworm/latest/SHA512SUMS"
readonly IPV4_REGEX='^([0-9]{1,3}\.){3}[0-9]{1,3}$'

TMP_DIR=""
cleanup() {
  if [[ -n "${TMP_DIR}" && -d "${TMP_DIR}" ]]; then
    rm -rf "${TMP_DIR}"
  fi
}
trap cleanup EXIT

validate_inputs() {
  if [[ "${EUID}" -ne 0 ]]; then
    log_json "error" "${COMPONENT}" "must run as root on Proxmox host"
    return 1
  fi
  require_cmd "${COMPONENT}" qm curl sha512sum nproc
  load_env_file "${COMPONENT}" "${ENV_FILE:-${SCRIPT_DIR}/../.env}"
  require_env "${COMPONENT}" K3S_VM_IP K3S_VM_GATEWAY K3S_VM_DNS K3S_VM_SSH_PUBKEY_PATH

  local var
  for var in K3S_VM_IP K3S_VM_GATEWAY K3S_VM_DNS; do
    if [[ ! "${!var}" =~ ${IPV4_REGEX} ]]; then
      log_json "error" "${COMPONENT}" "invalid IPv4 in ${var}: ${!var}"
      return 1
    fi
  done
  if [[ ! -r "${K3S_VM_SSH_PUBKEY_PATH}" ]]; then
    log_json "error" "${COMPONENT}" "cannot read SSH public key: ${K3S_VM_SSH_PUBKEY_PATH}"
    return 1
  fi
}

download_verified_image() {
  local work_dir="$1"
  local image_path="${work_dir}/${IMAGE_FILE}"
  local sums_path="${work_dir}/SHA512SUMS"

  log_json "info" "${COMPONENT}" "downloading Debian 12 cloud image and SHA512SUMS"
  curl --fail --silent --show-error --location \
    --connect-timeout 15 --max-time 300 -o "${sums_path}" "${SHA512_URL}"
  curl --fail --silent --show-error --location \
    --connect-timeout 15 --max-time 300 -o "${image_path}" "${IMAGE_URL}"

  grep " ${IMAGE_FILE}\$" "${sums_path}" > "${work_dir}/SHA512SUMS.target"
  (cd "${work_dir}" && sha512sum -c SHA512SUMS.target)
}

create_k3s_vm() {
  local image_path="$1"
  local cores
  cores="$(nproc)"

  qm create "${VM_ID}" \
    --name "${VM_NAME}" \
    --memory "${VM_MEMORY_MIB}" \
    --balloon 0 \
    --cores "${cores}" \
    --cpu host \
    --scsihw virtio-scsi-single \
    --net0 "virtio,bridge=${VM_BRIDGE}" \
    --ostype l26 \
    --agent enabled=1 \
    --onboot 1

  qm importdisk "${VM_ID}" "${image_path}" "${VM_STORAGE}"
  qm set "${VM_ID}" \
    --scsi0 "${VM_STORAGE}:vm-${VM_ID}-disk-0" \
    --boot order=scsi0 \
    --serial0 socket \
    --vga serial0 \
    --ide2 "${VM_STORAGE}:cloudinit" \
    --ciuser "${VM_USER}" \
    --ipconfig0 "ip=${K3S_VM_IP}/24,gw=${K3S_VM_GATEWAY}" \
    --nameserver "${K3S_VM_DNS}" \
    --sshkeys "${K3S_VM_SSH_PUBKEY_PATH}"
  qm resize "${VM_ID}" scsi0 "${VM_DISK_SIZE}"
}

ensure_vm_running() {
  if qm status "${VM_ID}" >/dev/null 2>&1; then
    qm set "${VM_ID}" --memory "${VM_MEMORY_MIB}" --balloon 0
  else
    TMP_DIR="$(mktemp -d)"
    download_verified_image "${TMP_DIR}"
    create_k3s_vm "${TMP_DIR}/${IMAGE_FILE}"
  fi

  if ! qm status "${VM_ID}" | grep -q "status: running"; then
    qm start "${VM_ID}"
  fi
  log_json "info" "${COMPONENT}" "VM ${VM_ID} (${VM_NAME}) running at ${K3S_VM_IP} with ${VM_MEMORY_MIB}MiB RAM"
}

main() {
  validate_inputs
  ensure_vm_running
}

main "$@"
