#!/usr/bin/env python3
"""Pack the RAM test image (Android boot header v2): BootShim + FD + isolated DTB as kernel, payload as ramdisk.

For "fastboot boot" only. The result holds Apple code when the payload does: never publish it.
Layout and size limit follow the Pad 8 Pro port (lenzhang/UniXNU-xiaomipad8pro), which ran on hardware of the
same bootloader generation; neither has been confirmed on yupei.
"""
import argparse
import hashlib
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ap = argparse.ArgumentParser()
for name in ('unixnu', 'uefi', 'fd', 'dtb', 'payload', 'out'):
    ap.add_argument(f'--{name}', type=Path, required=True)
a = ap.parse_args()
sys.path.insert(0, str(a.unixnu / 'scripts'))
from unixnu.bootimg import compile_shim  # noqa: E402

FD_BASE, FD_SIZE, LOAD, LOAD_SIZE, LIMIT, PAGE = 0xA7100000, 0x300000, 0xA8000000, 0x10000000, 250_000_000, 4096
fd, dtb, payload = a.fd.read_bytes(), a.dtb.read_bytes(), a.payload.read_bytes()
assert len(fd) == FD_SIZE and fd[40:44] == b'_FVH', 'firmware volume'
assert dtb[:4] == b'\xd0\x0d\xfe\xed' and struct.unpack_from('>I', dtb, 4)[0] == len(dtb), 'device tree'
assert payload[510:512] == b'\x55\xaa', 'payload is not a FAT volume'
with tempfile.TemporaryDirectory() as scratch:
    scratch = Path(scratch)
    kernel = compile_shim(a.uefi, FD_BASE, FD_SIZE, True, scratch) + fd + dtb
    (scratch / 'kernel').write_bytes(kernel)
    subprocess.run([sys.executable, a.uefi / 'Resources/Scripts/mkbootimg.py', '--header_version', '2', '--pagesize', str(PAGE),
                    '--base', '0', '--kernel_offset', '0x8000', '--ramdisk_offset', '0x1000000', '--tags_offset', '0x100',
                    '--dtb_offset', '0x1f00000', '--os_version', '16.0.0', '--os_patch_level', '2026-09',
                    '--kernel', scratch / 'kernel', '--ramdisk', a.payload, '--dtb', a.dtb, '-o', a.out], check=True)
image = a.out.read_bytes()
up = lambda n: -(-n // PAGE) * PAGE
ksize, _, rsize = struct.unpack_from('<3I', image, 8)
dsize = struct.unpack_from('<I', image, 1648)[0]
assert image[:8] == b'ANDROID!' and struct.unpack_from('<I', image, 40)[0] == 2
at = PAGE
for size, want, what in ((ksize, kernel, 'kernel'), (rsize, payload, 'payload'), (dsize, dtb, 'dtb')):
    assert image[at:at + size] == want, f'{what} does not round-trip'
    at += up(size)
assert kernel[56:60] == b'ARM\x64', 'arm64 image magic'
assert len(image) <= LIMIT, f'{len(image)} bytes: above {LIMIT}'
assert LOAD + len(image) <= LOAD + LOAD_SIZE
print(json.dumps({'image_bytes': len(image), 'sha256': hashlib.sha256(image).hexdigest(), 'kernel': ksize, 'payload': rsize,
                  'dtb': dsize, 'hardware_tested': False}, indent=1))
