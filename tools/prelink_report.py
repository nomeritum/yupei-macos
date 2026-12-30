"""Print a text summary of the prelink record. Names and counts only, no Apple code."""
import glob, json
for path in sorted(glob.glob('UniXNU/out/yupei/**/kernel/kernel*.json', recursive=True) + glob.glob('UniXNU/out/yupei/**/payload/payload.json', recursive=True)):
    if path.endswith('.map.json'):
        continue
    record = json.load(open(path))
    print('==', path.rsplit('/', 1)[-1])
    for key, value in record.items():
        if isinstance(value, (str, int, bool, float)):
            print(f'{key}: {value}')
        elif value is None:
            print(f'{key}: none')
        else:
            print(f'{key}: {len(value)} entries')
    for kind in ('missing', 'stubbed', 'unresolved'):
        for owner, targets in list((record.get(kind) or {}).items() if isinstance(record.get(kind), dict) else [])[:60]:
            print(kind, owner, len(targets), str(targets)[:300])
