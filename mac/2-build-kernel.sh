#!/bin/bash
# บิลด์เคอร์เนล (ยังไม่รวม kext ของ Apple) ไม่แตะแท็บเล็ต ทุกอย่างอยู่ใน ~/yupei-macos
set -euo pipefail
export PATH="/opt/homebrew/bin:$PATH"
UREV=32f40716dffe7b051b6412dc8330e80bb00a63ca
SREV=6d0c68f27e2e44446f21a62b569a164354c3233f
HERE=$(cd "$(dirname "$0")/.." && pwd); W="$HOME/yupei-macos"
[ "$(uname -s)" = Darwin ] || { echo "ต้องรันบน Mac"; exit 1; }
xcodebuild -version >/dev/null 2>&1 || { echo "ยังไม่มี Xcode ตัวเต็ม รัน 1-check.sh ก่อน"; exit 1; }
command -v brew >/dev/null || { echo "ยังไม่มี Homebrew"; exit 1; }
PK="python@3.13 llvm lld cmake ninja unifdef dtc mtools bison pkgconf zstd openssl@3"
miss=""; for p in $PK; do brew list --formula "$p" >/dev/null 2>&1 || miss="$miss $p"; done
if [ -n "$miss" ]; then
  echo "ต้องติดตั้งผ่าน Homebrew:$miss"; printf "ติดตั้งเลยไหม? (y/N) "; read -r a; [ "$a" = y ] || exit 1
  brew install $miss
fi
PY=$(brew --prefix python@3.13)/bin; mkdir -p "$W/bin"; ln -sf "$PY/python3.13" "$W/bin/python3"
export PATH="$W/bin:$(brew --prefix bison)/bin:$PATH"
get(){ # url dir rev
  [ -d "$W/$2/.git" ] || { mkdir -p "$W/$2"; git -C "$W/$2" init -q; git -C "$W/$2" remote add origin "$1"; }
  [ "$(git -C "$W/$2" rev-parse -q --verify HEAD 2>/dev/null || true)" = "$3" ] || { git -C "$W/$2" fetch -q --depth 1 origin "$3"; git -C "$W/$2" checkout -q "$3"; }
}
echo "[1/4] ดึงซอร์ส"
get https://github.com/UniXNU/UniXNU.git UniXNU "$UREV"
get https://github.com/MEIZU-22-SM8735-Development/UniXNU-SM8735-common.git UniXNU-SM8735-common "$SREV"
mkdir -p "$W/UniXNU-yupei"; cp -R "$HERE/UniXNU-yupei/." "$W/UniXNU-yupei/"
cd "$W/UniXNU"; D=../UniXNU-yupei; LOG="$W/build.log"
trap 'echo; echo "บิลด์ไม่ผ่าน ส่งไฟล์ $LOG และโฟลเดอร์ logs ใน $W/UniXNU/out/yupei มาให้ Claude ดู"' ERR
echo "[2/4] ตั้งค่า";  python3 unixnu defconfig yupei_macos_defconfig -D $D 2>&1 | tee "$LOG"
echo "[3/4] ดึงซอร์ส Apple"; python3 unixnu fetch -D $D 2>&1 | tee -a "$LOG"
echo "[4/4] บิลด์เคอร์เนล"; python3 unixnu build kernel -D $D --skip-prelink 2>&1 | tee -a "$LOG"
trap - ERR
K=$(find out/yupei -path '*kernel/kernel.macho' | head -1); [ -n "$K" ] || { echo "ไม่พบ kernel.macho"; exit 1; }
echo "สำเร็จ: $W/UniXNU/$K"; shasum -a 256 "$K"
