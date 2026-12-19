# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright>=1.50", "numpy>=2", "pillow>=10"]
# ///
"""uv run scripts/render_dashboard.py [--serve 8083 | --data-only | --cut A|D].

Use --claudia or --original for separate drawn cuts in outputs/dashboard/watch.
Chrome and FFmpeg render both scenarios by default. An optional 22 s local track at
outputs/dashboard/dance.wav replaces the built-in loop for preview and export.
Run with --key slop/chikaYo.mp4 once to prepare the optional local overlay.
"""

import argparse
import base64
import json
import shutil
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUT = ROOT / 'outputs/dashboard'
TRACK = OUT / 'dance.wav'
SHEET = OUT / 'overlay.webp'
INDEX = OUT / 'overlay.json'


def key_dance(source):
    # Pack just the opaque bounds so one seekable sheet fits in mobile GPU memory.
    width, height = 960, 540
    atlas = Image.new('RGBA', (6144, 6144))
    frames = []
    x = y = 0
    cmd = ['ffmpeg', '-v', 'error', '-xerror', '-i', str(source), '-frames:v', '264',
           '-vf', f'fps=12,scale={width}:{height}:flags=lanczos', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as decoder:
        for i in range(264):
            rgb = np.frombuffer(decoder.stdout.read(width*height*3), np.uint8).reshape(height, width, 3)
            r, g, b = rgb.astype(np.float32).transpose(2, 0, 1)
            # The source is pure green. Undo the matte on mixed edge pixels.
            spill = np.maximum(0, g - (r+b)/2)
            alpha = np.clip((241-spill)/218, 0, 1)
            scale = np.maximum(alpha, .01)
            rgba = np.stack([r/scale, np.minimum(g, (r+b)/2)/scale, b/scale, alpha*255], 2)
            frame = Image.fromarray(rgba.clip(0,255).astype(np.uint8))
            left, _, right, _ = frame.getbbox()
            w = right-left
            if x+w > atlas.width:
                x, y = 0, y+height+2
            if y+height > atlas.height:
                raise ValueError(f'Overlay too wide to pack at frame {i}')
            atlas.paste(frame.crop((left,0,right,height)), (x,y))
            frames.append([x,y,w,left])
            x += w+2
        if decoder.wait():
            raise subprocess.CalledProcessError(decoder.returncode, cmd)
    # Lossy WebP leaks green chroma from nearly transparent pixels into hair edges.
    atlas.crop((0,0,atlas.width,y+height)).save(SHEET, lossless=True, method=3)
    INDEX.write_text(json.dumps(dict(width=width, height=height, frames=frames))+'\n')


class Preview(SimpleHTTPRequestHandler):
    def end_headers(self):
        if TRACK.exists():
            self.send_header('X-Local-Track', 'dance.wav')
        if INDEX.exists() and SHEET.exists():
            self.send_header('X-Local-Dance', 'overlay.json')
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def translate_path(self, path):
        for file in (TRACK, SHEET, INDEX):
            if path == f'/dashboard/{file.name}':
                return str(file)
        return super().translate_path(path)


def export_economy():
    econ = json.loads((ROOT / 'data/interim/econ_explorer_outputs.json').read_text())
    cuts = {}
    for cut, path, last in [('A', 'plan_a_us', 2035), ('D', 'default_world_us', 2032)]:
        rows = {r['year']: r for r in econ[path]['rows']}
        cuts[cut] = {}
        for year in range(2025, last + 1):
            r = rows[year]
            cuts[cut][year] = dict(
                trillion=r['Y'] / 1e12,
                dividend=r['ubi_per_person'] if cut == 'A' else 0,
                participation=r['participation_rate'] * 100,
                automation=(r['ai_share'] + r['robot_share']) * 100,
                cognitive=r['human_cog_share'] * 100,
            )
    (DOCS / 'dashboard/economy.json').write_text(json.dumps(cuts, indent=2, allow_nan=False) + '\n')


def render(browser, url, cut, dancer):
    page = browser.new_page(viewport={'width': 730, 'height': 720})
    page.on('pageerror', lambda error: print(error, flush=True))
    if not dancer:
        dancer = 'chika' if INDEX.exists() and SHEET.exists() else 'claudia'
    hd = '&hd' if dancer == 'claudia' else ''
    page.goto(f'{url}/dashboard/?cut={cut}&paused&dancer={dancer}{hd}')
    page.wait_for_function('window.movie !== undefined', timeout=8000)
    frames, fps = page.evaluate('[movie.frames, movie.fps]')
    if TRACK.exists():
        audio_args = ['-i', str(TRACK)]
    else:
        audio = OUT / 'dance.f32'
        audio.write_bytes(base64.b64decode(page.evaluate('movie.audio()')))
        audio_args = ['-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', str(audio)]
    target = OUT / f'instability-2040-{cut}.mp4'
    if dancer != 'chika':
        target = OUT / 'watch' / f'{dancer}-{cut.lower()}.mp4'
        target.parent.mkdir(exist_ok=True)
    pending = target.with_suffix('.tmp.mp4')
    cmd = [
        'ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', str(fps), '-i', '-',
        *audio_args, '-t', str(frames / fps),
        '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
        '-metadata', 'comment=' + page.locator('#site').get_attribute('href'),
        '-movflags', '+faststart', str(pending),
    ]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder:
        for i in range(frames):
            png = base64.b64decode(page.evaluate('i => movie.png(i)', i))
            encoder.stdin.write(png)
        encoder.stdin.close()
        if encoder.wait():
            raise subprocess.CalledProcessError(encoder.returncode, cmd)
    pending.replace(target)
    page.close()
    print(target, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--data-only', action='store_true')
    mode.add_argument('--cut', choices=['A', 'D'])
    mode.add_argument('--serve', type=int, metavar='PORT')
    mode.add_argument('--key', type=Path, metavar='GREEN_SCREEN')
    cast = parser.add_mutually_exclusive_group()
    for name in ['original', 'claudia']:
        cast.add_argument(f'--{name}', dest='dancer', action='store_const', const=name)
    args = parser.parse_args()
    export_economy()
    if not args.data_only:
        OUT.mkdir(exist_ok=True, parents=True)
        if args.key:
            key_dance(args.key)
            raise SystemExit
        handler = partial(Preview, directory=str(DOCS))
        if args.serve:
            with ThreadingHTTPServer(('127.0.0.1', args.serve), handler) as preview:
                print(f'http://localhost:{args.serve}/dashboard/', flush=True)
                preview.serve_forever()
        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
            Thread(target=server.serve_forever, daemon=True).start()
            browser = pw.chromium.launch(executable_path=shutil.which('google-chrome'))
            for cut in args.cut or 'AD':
                render(browser, f'http://127.0.0.1:{server.server_port}', cut, args.dancer)
            browser.close()
            server.shutdown()
