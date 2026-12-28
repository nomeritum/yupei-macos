#!/usr/bin/env bash
# Lay yupeiPkg over a uefi-sheng checkout at the commit in upstream.toml.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd); TREE=${1:?usage: apply-overlay.sh <uefi-sheng>}
[ -d "$TREE/BootShim" ] || { echo "not a uefi-sheng checkout" >&2; exit 1; }
cp -a "$HERE/Platforms/Xiaomi/yupeiPkg" "$TREE/Platforms/Xiaomi/"
cp "$HERE/Resources/Configs/yupei.toml" "$TREE/Resources/Configs/"
git -C "$TREE" apply --check "$HERE/patches/BootShim.S.patch" 2>/dev/null && git -C "$TREE" apply "$HERE/patches/BootShim.S.patch" || git -C "$TREE" apply --check --reverse "$HERE/patches/BootShim.S.patch"
mkdir -p "$TREE/Binaries/yupei"; cp -a "$TREE/Binaries/onyx/RawFiles" "$TREE/Binaries/yupei/"
