# /// script
# dependencies = ['numpy', 'scipy']
# ///
"""Decode the supplied Unity clip and verify alignment against the local 22 s track.

uv run scripts/dashboard/decode_dance.py slop/4082*.unitypackage
The preview also needs pixiv's VRM1_Constraint_Twist_Sample as sample.vrm,
three@0.187.0 and @pixiv/three-vrm@3.6.1 in the paths listed in render_dashboard.py.
These assets and the music stay local, outside the public site.
"""

import argparse
import json
import re
import subprocess
import tarfile
from pathlib import Path

import numpy as np
from scipy.signal import correlate

OUT = Path(__file__).resolve().parents[2] / 'outputs/dashboard'
FPS = 30
RATE = 8000


def audio(content):
    cmd = ['ffmpeg', '-v', 'error', '-i', 'pipe:0', '-ar', str(RATE), '-ac', '1', '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(cmd, input=content), dtype='<f4')


def check_alignment(original, track):
    # Check both the start offset and any drift across the segment used by rig.js.
    for start in range(0, 20, 5):
        clip = track[RATE*start:RATE*(start+5)]
        correlations = correlate(original, clip, mode='valid')
        i = np.argmax(abs(correlations))
        strength = correlations[i] / np.linalg.norm(original[i:i+len(clip)]) / np.linalg.norm(clip)
        offset = i/RATE - start
        print(f'{start:2d}s: source offset {offset:.6f}s, r={strength:.3f}')
        if round(offset*FPS) != 327 or abs(strength) < .5:
            raise ValueError('Track does not match the dance at the expected source frame 327')


def curves(text):
    # Unity stores cubic Hermite keys with separate incoming and outgoing slopes.
    t = np.arange(92*FPS) / FPS
    for part in text.split(b'  - curve:')[1:]:
        name = part.split(b'    attribute: ')[1].splitlines()[0].decode()
        keys = np.array(re.findall(rb'        time: (\S+)\n        value: (\S+)\n        inSlope: (\S+)\n        outSlope: (\S+)', part), float)
        j = np.searchsorted(keys[:, 0], t, side='right').clip(1, len(keys)-1)
        t0, y0, _, m0 = keys[j-1].T
        t1, y1, m1, _ = keys[j].T
        dt = t1-t0
        u = np.clip((t-t0)/dt, 0, 1)
        values = (1-u)**2*((1+2*u)*y0 + u*dt*m0) + u*u*((3-2*u)*y1 - (1-u)*dt*m1)
        yield name, values.round(5).tolist()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package', type=Path)
    args = parser.parse_args()
    with tarfile.open(args.package) as pack:
        clip = pack.extractfile('0937294e2debb0043b84f4fe85f61729/asset').read()
        song = pack.extractfile('841488877f037b04aa32d868fe285e8a/asset').read()
    check_alignment(audio(song), audio((OUT / 'dance.wav').read_bytes()))
    motion = dict(curves(clip.split(b'  m_SampleRate:')[0]))
    dest = OUT / 'watch/vrm/motion.json'
    dest.parent.mkdir(parents=True, exist_ok=True)
    encoded = json.dumps(motion, separators=(',', ':'), allow_nan=False)
    if not dest.exists() or dest.read_text() != encoded:
        dest.write_text(encoded)
    print(f'{len(motion)} curves → {dest}')
