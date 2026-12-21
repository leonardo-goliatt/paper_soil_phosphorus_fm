#!/usr/bin/env bash
set -euo pipefail
git add -A
git commit -m "${1:-Update phosphorus benchmark}"
git push
