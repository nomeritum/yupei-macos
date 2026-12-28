#!/usr/bin/env python3
"""Build libYupeiHooks.a with the kernel's own C compile record. Runs from the build tree."""
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

tree = Path.cwd().resolve()
source = Path(__file__).resolve().parents[1] / 'drivers/YupeiHooks/YupeiHooks.c'
record = tree / 'build/xnu/ios-obj/DEVELOPMENT_ARM64_BCM2837/bsd/DEVELOPMENT/kern_exit.o.json'
if not record.is_file():
    sys.exit(f'compile record missing: {record}')
spec = importlib.util.spec_from_file_location('source_drivers', tree / 'scripts/build-sheng-source-drivers.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)
data = json.loads(record.read_text().strip().rstrip(','))
out = tree / 'build/yupei-hooks'
out.mkdir(parents=True, exist_ok=True)
command = helper.compile_command(data, source, out / 'YupeiHooks.o', [], [])
result = subprocess.run(command, cwd=data['directory'], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
if result.returncode:
    sys.exit(result.stdout[-6000:])
archive = out / 'libYupeiHooks.a'
archive.unlink(missing_ok=True)
subprocess.run([shutil.which('llvm-ar') or 'ar', 'rcs', str(archive), str(out / 'YupeiHooks.o')], check=True)
print(f'YupeiHooks: {archive} PASS')
