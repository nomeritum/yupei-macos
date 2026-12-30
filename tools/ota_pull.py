#!/usr/bin/env python3
"""Read named partitions out of a full-OTA zip over HTTP ranges, checked against the hashes in its manifest."""
import bz2
import hashlib
import lzma
import struct
import sys
import time
import urllib.request
from pathlib import Path

url, out, names = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
out.mkdir(parents=True, exist_ok=True)
fetched = 0


def get(start, length):
    global fetched
    for attempt in range(5):
        try:
            request = urllib.request.Request(url, headers={'Range': f'bytes={start}-{start + length - 1}'})
            with urllib.request.urlopen(request, timeout=120) as reply:
                assert reply.status == 206, f'no range support: {reply.status}'
                data = reply.read()
            assert len(data) == length
            fetched += length
            return data
        except (OSError, AssertionError) as error:
            print('retry', error, flush=True)
            time.sleep(5)
    sys.exit('download failed')


def fields(data):
    pos = 0
    def varint():
        nonlocal pos
        value = shift = 0
        while True:
            byte = data[pos]
            pos += 1
            value |= (byte & 127) << shift
            if byte < 128:
                return value
            shift += 7
    while pos < len(data):
        key = varint()
        kind = key & 7
        if kind == 0:
            yield key >> 3, varint()
        elif kind == 2:
            size = varint()
            yield key >> 3, data[pos:pos + size]
            pos += size
        else:
            size = {1: 8, 5: 4}[kind]
            yield key >> 3, data[pos:pos + size]
            pos += size


with urllib.request.urlopen(urllib.request.Request(url, method='HEAD'), timeout=60) as reply:
    total = int(reply.headers['Content-Length'])
print('zip bytes', total)
tail = get(total - 65536, 65536)
end = tail.rfind(b'PK\5\6')
size, offset = struct.unpack_from('<2I', tail, end + 12)
loc = tail.rfind(b'PK\6\7')
if loc >= 0:
    record = get(struct.unpack_from('<Q', tail, loc + 8)[0], 56)
    size, offset = struct.unpack_from('<2Q', record, 40)
central, pos, payload = get(offset, size), 0, None
while pos < len(central):
    assert central[pos:pos + 4] == b'PK\1\2'
    method = struct.unpack_from('<H', central, pos + 10)[0]
    csize, usize, nlen, elen, clen = struct.unpack_from('<2I3H', central, pos + 20)
    header = struct.unpack_from('<I', central, pos + 42)[0]
    name = central[pos + 46:pos + 46 + nlen].decode()
    extra = central[pos + 46 + nlen:pos + 46 + nlen + elen]
    if name == 'payload.bin':
        assert method == 0, 'payload.bin is compressed'
        if header == 0xffffffff:
            at = 0
            while struct.unpack_from('<H', extra, at)[0] != 1:
                at += 4 + struct.unpack_from('<H', extra, at + 2)[0]
            skip = 8 * ((usize == 0xffffffff) + (csize == 0xffffffff))
            header = struct.unpack_from('<Q', extra, at + 4 + skip)[0]
        payload = header
    pos += 46 + nlen + elen + clen
assert payload is not None, 'no payload.bin'
local = get(payload, 30)
base = payload + 30 + sum(struct.unpack_from('<2H', local, 26))
magic, version, msize, ssize = struct.unpack('>4sQQI', get(base, 24))
assert magic == b'CrAU' and version == 2
manifest, data_base, block = get(base + 24, msize), base + 24 + msize + ssize, 4096
todo = set(names)
for number, value in fields(manifest):
    if number == 3:
        block = value
    if number != 13:
        continue
    part = list(fields(value))
    name = next(v for n, v in part if n == 1).decode()
    if name not in todo:
        continue
    info = dict(fields(next(v for n, v in part if n == 7)))
    image = bytearray(info[1])
    for raw in (v for n, v in part if n == 8):
        op = {}
        extents = []
        for n, v in fields(raw):
            if n == 6:
                extents.append(dict(fields(v)))
            else:
                op[n] = v
        kind = op.get(1, 0)
        if kind in (6, 7):
            continue
        blob = get(data_base + op.get(2, 0), op[3])
        assert hashlib.sha256(blob).digest() == op[8]
        if kind == 1:
            blob = bz2.decompress(blob)
        elif kind == 8:
            blob = lzma.decompress(blob)
        elif kind == 14:
            import zstandard
            blob = zstandard.ZstdDecompressor().decompressobj().decompress(blob)
        else:
            assert kind == 0, f'unsupported operation {kind}'
        at = 0
        for extent in extents:
            start, count = extent.get(1, 0) * block, extent[2] * block
            image[start:start + count] = blob[at:at + count]
            at += count
    assert len(image) == info[1] and hashlib.sha256(image).digest() == info[2], f'{name}: hash mismatch'
    (out / f'{name}.img').write_bytes(image)
    print(f'{name}: {len(image)} bytes, manifest hash ok', flush=True)
    todo.discard(name)
assert not todo, f'not in payload: {todo}'
print(f'fetched {fetched} bytes')
