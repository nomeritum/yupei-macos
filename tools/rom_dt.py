#!/usr/bin/env python3
"""Split the stock dtbo.img and vendor_boot.img and compare their memory map with ours. Prints facts only."""
import hashlib
import struct
import sys
from pathlib import Path

import libfdt

rom, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
dtbo = (rom / 'dtbo.img').read_bytes()
magic, total, hsize, esize, count, eoff, page, version = struct.unpack_from('>8I', dtbo)
assert magic == 0xd7b7ab1e, hex(magic)
print(f'dtbo: {count} entries, version {version}, sha256 {hashlib.sha256(dtbo).hexdigest()}')
chosen = []
for i in range(count):
    size, off = struct.unpack_from('>2I', dtbo, eoff + i * esize)
    blob = dtbo[off:off + size]
    fdt = libfdt.Fdt(blob)
    def ids(name):
        prop = fdt.getprop(0, name, quiet=(libfdt.NOTFOUND,))
        return prop.as_uint32_list() if not isinstance(prop, int) else None
    print(f'  [{i}] {size} bytes msm={ids("qcom,msm-id")} board={ids("qcom,board-id")} miboard={ids("xiaomi,miboard-id")} sha256 {hashlib.sha256(blob).hexdigest()[:16]}')
    if ids('xiaomi,miboard-id') == [0xa, 0]:
        chosen.append(blob)
assert len(chosen) == 1, f'{len(chosen)} yupei overlays'
(out / 'overlay.dtbo').write_bytes(chosen[0])

vb = (rom / 'vendor_boot.img').read_bytes()
assert vb[:8] == b'VNDRBOOT'
ver, page, _, _, rsize = struct.unpack_from('<5I', vb, 8)
hsize, dsize = struct.unpack_from('<2I', vb, 8 + 20 + 2048 + 4 + 16)
up = lambda n: (n + page - 1) // page * page
start = up(hsize) + up(rsize)
blob, pos, bases = vb[start:start + dsize], 0, []
while (pos := blob.find(b'\xd0\x0d\xfe\xed', pos)) >= 0:
    size = struct.unpack_from('>I', blob, pos + 4)[0]
    one = blob[pos:pos + size]
    fdt = libfdt.Fdt(one)
    msm = fdt.getprop(0, 'qcom,msm-id').as_uint32_list()
    print(f'vendor_boot v{ver} base dtb: {size} bytes msm={[hex(v) for v in msm]}')
    if 0x2b6 in msm[::2]:
        bases.append(one)
    pos += size
assert len(bases) == 1, f'{len(bases)} bases for msm-id 0x2b6'
(out / 'base.dtb').write_bytes(bases[0])

ours = [(int(a, 16), int(b, 16), n) for a, b, n in (l.split() for l in Path(__file__).with_name('reserved.txt').read_text().splitlines())]
fdt = libfdt.Fdt(bases[0])
node, stock = fdt.first_subnode(fdt.path_offset('/reserved-memory'), quiet=(libfdt.NOTFOUND,)), []
while node >= 0:
    prop = fdt.getprop(node, 'reg', quiet=(libfdt.NOTFOUND,))
    if not isinstance(prop, int):
        v = prop.as_uint32_list()
        stock.append((v[0] << 32 | v[1], v[2] << 32 | v[3], fdt.get_name(node)))
    node = fdt.next_subnode(node, quiet=(libfdt.NOTFOUND,))
bad = 0
for base, size, name in sorted(stock):
    end, at = base + size, base
    for b, s, _ in sorted(ours):
        if b <= at < b + s:
            at = b + s
    covered = at >= end
    bad += not covered
    print(f'  {"ok  " if covered else "GAP "} {base:#x}+{size:#x} {name}')
print(f'stock reservations {len(stock)}, not covered by our map: {bad}')
