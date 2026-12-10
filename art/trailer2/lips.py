# /// script
# dependencies = ["numpy"]
# ///
"""Measures how loud the characters' LT2 trailer lines are, 60 times a second, so their mouths can follow while filming.
Reads the picked takes from build/trailer2/picks.json and writes build/trailer2/lips/<id>.txt.   uv run art/trailer2/lips.py"""
import json, os, subprocess
import numpy as np

T = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'build', 'trailer2')
CHARACTERS = ('02', '04', '06', '07', '08')
os.makedirs(f'{T}/lips', exist_ok=True)
picks = json.load(open(f'{T}/picks.json'))
for k in CHARACTERS:
    f = picks[k]['file']
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', f if os.path.isabs(f) else os.path.join(T, '..', '..', f), '-ar', '24000', '-ac', '1', '-f', 'f32le', '-'],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.float32)
    level = np.array([np.sqrt((a[max(0, i - 400):i + 600] ** 2).mean()) for i in range(0, len(a), 400)])
    level = np.clip(level / np.percentile(level, 92), 0, 1.1) ** .8
    open(f'{T}/lips/{k}.txt', 'w').write(' '.join(f'{x:.3f}' for x in level))
    print(k, os.path.basename(f), f'{len(level) / 60:.2f}s')
