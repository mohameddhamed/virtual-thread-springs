#!/usr/bin/env bash
set -euo pipefail

# scripts/fetch_raw_evidence.sh
# Automated retrieval and SHA-256 verification of the raw benchmark evidence corpus.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
RESULTS_DIR="${REPO_ROOT}/results"
CHECKSUMS_FILE="${RESULTS_DIR}/SHA256SUMS"
ARCHIVE_NAME="virtual-threads-raw-evidence.tar.gz"
REMOTE_URL="${RAW_EVIDENCE_URL:-}"

echo "==> Verifying raw benchmark evidence in ${RESULTS_DIR}..."

if [ ! -f "${CHECKSUMS_FILE}" ]; then
  echo "Error: ${CHECKSUMS_FILE} not found." >&2
  exit 1
fi

# Check if evidence is already unpacked and valid
if command -v sha256sum >/dev/null 2>&1; then
  CHECK_CMD="sha256sum -c"
elif command -v shasum >/dev/null 2>&1; then
  CHECK_CMD="shasum -a 256 -c"
else
  CHECK_CMD="python3 -c '
import sys, hashlib
all_ok = True
for line in open(sys.argv[1]):
    line = line.strip()
    if not line: continue
    exp, fn = line.split(None, 1)
    try:
        act = hashlib.sha256(open(fn, \"rb\").read()).hexdigest()
        if act != exp:
            print(f\"FAIL {fn}\")
            all_ok = False
        else:
            print(f\"{fn}: OK\")
    except Exception as e:
        print(f\"MISSING {fn}: {e}\")
        all_ok = False
sys.exit(0 if all_ok else 1)
' "
fi

cd "${RESULTS_DIR}"
echo "==> Running SHA-256 verification against ${CHECKSUMS_FILE}..."
if eval "${CHECK_CMD} SHA256SUMS" > /dev/null 2>&1; then
  echo "==> All 543 raw benchmark evidence artifacts verified successfully."
  exit 0
fi

echo "==> Local files missing or mismatched. Attempting archive retrieval..."
ARCHIVE_TMP=""
if [ -f "${REPO_ROOT}/${ARCHIVE_NAME}" ]; then
  echo "==> Verifying and unpacking local ${ARCHIVE_NAME} (preserving checkout SHA256SUMS)..."
  ARCHIVE_TMP="$(mktemp -d)"
  tar -xzf "${REPO_ROOT}/${ARCHIVE_NAME}" -C "${ARCHIVE_TMP}" SHA256SUMS
  if ! cmp -s "${ARCHIVE_TMP}/SHA256SUMS" "${CHECKSUMS_FILE}"; then
    rm -rf "${ARCHIVE_TMP}"
    echo "Error: Archive SHA256SUMS does not match authoritative checkout ${CHECKSUMS_FILE}." >&2
    exit 1
  fi
  rm -rf "${ARCHIVE_TMP}"
  tar --exclude='SHA256SUMS' -xzf "${REPO_ROOT}/${ARCHIVE_NAME}" -C "${RESULTS_DIR}"
elif [ -n "${REMOTE_URL}" ]; then
  echo "==> Fetching from remote URL: ${REMOTE_URL}..."
  if command -v curl >/dev/null 2>&1; then
    curl -fSL "${REMOTE_URL}" -o "${REPO_ROOT}/${ARCHIVE_NAME}"
  elif command -v wget >/dev/null 2>&1; then
    wget -O "${REPO_ROOT}/${ARCHIVE_NAME}" "${REMOTE_URL}"
  else
    echo "Error: Neither curl nor wget found." >&2
    exit 1
  fi
  ARCHIVE_TMP="$(mktemp -d)"
  tar -xzf "${REPO_ROOT}/${ARCHIVE_NAME}" -C "${ARCHIVE_TMP}" SHA256SUMS
  if ! cmp -s "${ARCHIVE_TMP}/SHA256SUMS" "${CHECKSUMS_FILE}"; then
    rm -rf "${ARCHIVE_TMP}"
    echo "Error: Remote archive SHA256SUMS does not match authoritative checkout ${CHECKSUMS_FILE}." >&2
    exit 1
  fi
  rm -rf "${ARCHIVE_TMP}"
  tar --exclude='SHA256SUMS' -xzf "${REPO_ROOT}/${ARCHIVE_NAME}" -C "${RESULTS_DIR}"
else
  echo "Error: Local evidence files incomplete in ${RESULTS_DIR} and RAW_EVIDENCE_URL is not set." >&2
  echo "Please place ${ARCHIVE_NAME} in repository root or set RAW_EVIDENCE_URL to your archive endpoint." >&2
  exit 1
fi

echo "==> Re-running SHA-256 verification against checkout ${CHECKSUMS_FILE}..."
eval "${CHECK_CMD} SHA256SUMS"
echo "==> Verification completed successfully."
echo "    Privacy notice: 136 frozen JFR recordings contain jdk.InitialEnvironmentVariable metadata; share raw archive only under authorized research review."
