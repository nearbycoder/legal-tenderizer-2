"""Adds the sequel's extra materials (pal_cast.py, pal_machines.py, pal_wings.py) to game/Assets/Art/palette.json.
Existing entries are never changed. Run with plain python, then "Legal Tenderizer/Rebuild Palette" in Unity."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'game', 'Assets', 'Art', 'palette.json')
ROW = re.compile(r"'([A-Za-z0-9_]+)'\s*:\s*\('(#[0-9A-Fa-f]{6})',\s*([-0-9.]+),\s*([-0-9.]+),\s*([-0-9.]+)\)")
data = json.load(open(OUT))
have = {i['name'] for i in data['items']}
added = []
for f in sorted(os.listdir(HERE)):
    if not f.startswith('pal_') or not f.endswith('.py'):
        continue
    for m in ROW.finditer(open(os.path.join(HERE, f)).read()):
        n = m.group(1)
        if n in have:
            continue
        data['items'].append({'name': n, 'hex': m.group(2), 'metal': float(m.group(3)), 'smooth': float(m.group(4)),
                              'emit': float(m.group(5))})
        have.add(n)
        added.append(n)
json.dump(data, open(OUT, 'w'), indent=1)
print(len(added), 'added:', ' '.join(added))
