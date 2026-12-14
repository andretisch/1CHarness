#!/usr/bin/env bash
# Thin wrapper for environments that have bash. Prefer: python scripts/verify_harness.py
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$ROOT/scripts/verify_harness.py"
