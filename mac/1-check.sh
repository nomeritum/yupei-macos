#!/bin/bash
# อ่านสเปกอย่างเดียว ไม่ติดตั้งและไม่แก้อะไร
export PATH="/opt/homebrew/bin:$HOME/.homebrew/bin:$PATH"
bad=0
say(){ printf '%-14s %s\n' "$1" "$2"; }
echo "=== ตรวจ Mac สำหรับบิลด์เคอร์เนล Pad 8 ==="
say "ชิป" "$(sysctl -n machdep.cpu.brand_string 2>/dev/null)"
say "RAM" "$(( $(sysctl -n hw.memsize 2>/dev/null || echo 0) / 1073741824 )) GB"
say "macOS" "$(sw_vers -productVersion 2>/dev/null)"
free=$(df -g "$HOME" 2>/dev/null | awk 'NR==2{print $4}'); say "พื้นที่ว่าง" "${free:-?} GB"
if [ "${free:-0}" -lt 60 ]; then echo "  -> ควรว่างอย่างน้อย 60 GB (ค่าประมาณ รวม Xcode)"; bad=1; fi
if xcodebuild -version >/dev/null 2>&1; then say "Xcode" "$(xcodebuild -version | tr '\n' ' ')"
else say "Xcode" "ยังไม่มี (ต้องเป็นตัวเต็ม ไม่ใช่แค่ Command Line Tools)"; bad=1; fi
if command -v brew >/dev/null; then say "Homebrew" "$(brew --prefix)"; [ "$(brew --prefix)" = /opt/homebrew ] || { echo "  -> ตัวบิลด์คาดว่าอยู่ที่ /opt/homebrew"; bad=1; }
else say "Homebrew" "ยังไม่มี"; bad=1; fi
for t in python3 cmake ninja unifdef dtc lzfse; do command -v $t >/dev/null && say "$t" "มี" || say "$t" "ยังไม่มี"; done
[ $bad = 0 ] && echo "ผล: พร้อมไปขั้นที่ 2" || echo "ผล: ยังไม่พร้อม ส่งข้อความทั้งหมดนี้กลับมาให้ Claude ดูได้เลย"
