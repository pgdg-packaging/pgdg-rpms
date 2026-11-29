#!/usr/bin/bash

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/aws_sync_config.sh"

# Default values
OS_NAME=""
ARCH=""
OS_VERSION=""
PG_VERSION=""
DEBUG=0
DRY_RUN=0
extras=""
non_free=0
delete_testing=0

usage() {
  cat <<EOF
Usage: $0 [--os-name <os>] [--arch <arch>] [--os-version <ver>] [--pg-version <pg>] [--delete-testing] [--dry-run] [--debug]

Optional:
  --os-name        fedora, redhat, sles, opensuse, or amzn (if omitted, runs
                   for all)
  --arch           aarch64, ppc64le, x86_64 (default: all)
  --os-version     OS version (if omitted, runs for all valid versions)
  --pg-version     PostgreSQL version (if omitted, runs for all)
  --delete-testing Remove the matching local testing repos after a sync
  --dry-run        Simulate the operations
  --debug          Show debug output
  --extras=1       Sync the extras repo too (if there is one for this OS)

Redhat only:
  --non-free
EOF
  exit 1
}

# Parse CLI
while [[ $# -gt 0 ]]; do
  case "$1" in
    --os-name) OS_NAME="$2"; shift ;;
    --arch) ARCH="$2"; shift ;;
    --os-version) OS_VERSION="$2"; shift ;;
    --pg-version) PG_VERSION="$2"; shift ;;
    --extras=*) extras="${1#*=}" ;;
    --non-free) non_free=1 ;;
    --delete-testing) delete_testing=1 ;;
    --dry-run) DRY_RUN=1 ;;
    --debug) DEBUG=1 ;;
    --help) usage ;;
    *) echo "Unknown option: $1"; usage ;;
  esac
  shift
done

# Validate OS_NAME if provided
if [[ -n "$OS_NAME" ]] && ! is_valid "$OS_NAME" "${VALID_OS[@]}"; then
  echo "Invalid OS name: $OS_NAME"
  echo "Valid OS names: ${VALID_OS[*]}"
  exit 1
fi

# Set OS-specific variables: os (the name that aws_sync.sh expects) and
# VALID_OS_VERSIONS
# Usage: set_os_vars <os name>
set_os_vars() {
  case "$1" in
    redhat)
      os="rhel"
      VALID_OS_VERSIONS=("${VALID_REDHAT_OS_VERSIONS[@]}")
      ;;
    fedora)
      os="fedora"
      VALID_OS_VERSIONS=("${VALID_FEDORA_OS_VERSIONS[@]}")
      ;;
    sles)
      os="sles"
      VALID_OS_VERSIONS=("${VALID_SLES_OS_VERSIONS[@]}")
      ;;
    opensuse)
      os="opensuse"
      VALID_OS_VERSIONS=("${VALID_OPENSUSE_OS_VERSIONS[@]}")
      ;;
    amzn)
      os="amzn"
      VALID_OS_VERSIONS=("${VALID_AMZN_OS_VERSIONS[@]}")
      ;;
    *)
      echo "Unsupported OS name: $1"
      exit 1
      ;;
  esac
}

# Validate arch if provided
if [[ -n "$ARCH" ]] && ! is_valid "$ARCH" "${VALID_ARCH[@]}"; then
  echo "Invalid arch: $ARCH"
  echo "Valid architectures: ${VALID_ARCH[*]}"
  exit 1
fi

# Validate pg version if provided
if [[ -n "$PG_VERSION" ]] && ! is_valid "$PG_VERSION" "${VALID_PG_VERSIONS[@]}"; then
  echo "Invalid pg-version: $PG_VERSION"
  echo "Valid versions: ${VALID_PG_VERSIONS[*]}"
  exit 1
fi

# Validate non-free is only used with redhat
if [[ $non_free -eq 1 && -n "$OS_NAME" && "$OS_NAME" != "redhat" ]]; then
  echo "--non-free is only supported with --os-name redhat."
  exit 1
fi

# --non-free is mutually exclusive with --extras only
if [[ $non_free -eq 1 && -n "$extras" ]]; then
  echo "--non-free cannot be combined with --extras."
  exit 1
fi

# Build the list of OS names: all of them, unless --os-name is given. The
# non-free repos exist only for redhat. If only --os-version is given, use
# the OS names which have that version.
os_names=("$OS_NAME")
if [[ -z "$OS_NAME" ]]; then
  os_names=()
  for name in "${VALID_OS[@]}"; do
    [[ $non_free -eq 1 && "$name" != "redhat" ]] && continue
    set_os_vars "$name"
    if [[ -z "$OS_VERSION" ]] || is_valid "$OS_VERSION" "${VALID_OS_VERSIONS[@]}"; then
      os_names+=("$name")
    fi
  done
  if [[ ${#os_names[@]} -eq 0 ]]; then
    echo "Invalid os-version: $OS_VERSION"
    exit 1
  fi
fi

# Confirm before looping over multiple combinations
if [[ -z "$PG_VERSION" || -z "$OS_VERSION" || ${#os_names[@]} -gt 1 ]]; then
  echo "You're about to run sync for multiple combinations (${os_names[*]})."
  echo -n "Are you sure? [Y/n]: "
  read -r ans
  [[ "$ans" != "Y" ]] && echo "Aborted." && exit 1
fi

# Build combinations (use all valid values when a dimension is unspecified)
pg_versions=("${PG_VERSION:-}")
[[ -z "$PG_VERSION" ]] && pg_versions=("${VALID_PG_VERSIONS[@]}")

# Run one aws_sync.sh invocation, logging failures instead of aborting.
# Usage: run_sync <extra aws_sync.sh args>...
run_sync() {
  local cmd="$SCRIPT_DIR/aws_sync.sh --os $os --ver $osv $*"
  [[ -n "$ARCH"   ]] && cmd+=" --arch $ARCH"
  [[ $delete_testing -eq 1 ]] && cmd+=" --delete-testing"
  [[ $DRY_RUN -eq 1 ]] && cmd+=" --dry-run"
  [[ $DEBUG   -eq 1 ]] && cmd+=" --debug"

  echo "Running: $cmd"
  if ! eval "$cmd"; then
    echo "[FAIL] $cmd" >> "$SCRIPT_DIR/aws_sync_archive_failures.log"
  fi
}

# Run syncs — arch is handled inside aws_sync.sh when --arch is omitted.
for name in "${os_names[@]}"; do
  set_os_vars "$name"

  os_versions=("$OS_VERSION")
  [[ -z "$OS_VERSION" ]] && os_versions=("${VALID_OS_VERSIONS[@]}")

  for osv in "${os_versions[@]}"; do
    if [[ $non_free -eq 1 ]]; then
      for pg in "${pg_versions[@]}"; do
        run_sync --pg "$pg" --non-free
      done
      continue
    fi

    # The common and extras repos are not PG specific: sync them once per
    # OS version. aws_sync.sh syncs the common repo when --pg is omitted.
    if [[ -n "$extras" ]]; then
      run_sync "--extras=$extras"
    else
      run_sync
    fi

    for pg in "${pg_versions[@]}"; do
      run_sync --pg "$pg"
    done
  done
done

exit 0
