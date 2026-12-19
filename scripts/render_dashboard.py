# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright>=1.50", "numpy>=2", "pillow>=10"]
# ///
"""uv run scripts/render_dashboard.py [--serve 8083 | --data-only | --cut A|R|D].

`just run` refreshes the tracked dashboard data with --data-only.
Use --vrm, --claudia or --original for separate cuts in outputs/dashboard/watch.
Claudia 3D plays from the baked frames in docs/dashboard/vrm/. Use --chika for the keyed overlay.
Run --bake-vrm (needs the local rig in outputs/dashboard/watch/vrm) after changing the costume or choreography.
Chrome and FFmpeg render all three views by default, with the built-in 178 BPM track.
Run with --key slop/chikaYo.mp4 once to prepare the optional local overlay.
"""

import argparse
import base64
import csv
import io
import json
import shutil
import subprocess
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
OUT = ROOT / 'outputs/dashboard'
SHEET = OUT / 'overlay.webp'
INDEX = OUT / 'overlay.json'
VRM = OUT / 'watch/vrm'
VRM_ASSETS = ('motion.json', 'sample.vrm', 'lib/three.module.js', 'lib/three.core.js',
              'lib/three-vrm.js', 'lib/GLTFLoader.js', 'utils/BufferGeometryUtils.js', 'utils/SkeletonUtils.js')
VRM_READY = all((VRM / name).is_file() for name in VRM_ASSETS)
# Baked 3D frames are tracked in docs so GitHub Pages can play them without the rig.
BAKED = DOCS / 'dashboard/vrm'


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


def bake_vrm(browser, url):
    for path in ('slow', 'race'):
        bake_path(browser, url, path)


def bake_path(browser, url, path):
    # Crop each transparent frame before packing to keep the decoded sheet small.
    cache, positions = BAKED / f'dance-{path}.webp', BAKED / f'dance-{path}.json'
    page = browser.new_page()
    page.goto(f'{url}/dashboard/?paused&dancer=none')
    page.wait_for_function('!!window.movie')
    count = page.evaluate('''async race => {
      const {renderRig, travel} = await import('./vrm/rig.js')
      const layer = document.createElement('canvas')
      layer.width=730; layer.height=342
      const ctx=layer.getContext('2d')
      window.snap = i => {
        ctx.setTransform(1,0,0,1,0,-347)
        ctx.clearRect(0,347,730,342)
        renderRig(ctx,i,race)
        return [travel(i),layer.toDataURL().split(',')[1]]
      }
      return movie.frames
    }''', path == 'race')
    atlas = Image.new('RGBA', (6144, 6144))
    frames = []
    x = y = 0
    for i in range(count):
        shift, encoded = page.evaluate('i => snap(i)', i)
        frame = Image.open(io.BytesIO(base64.b64decode(encoded)))
        left, top, right, bottom = frame.getbbox()
        if top == 0 or bottom == frame.height or left <= 210+shift or right >= 520+shift:
            raise ValueError(f'Clipped frame {i}: {frame.getbbox()}, offset={shift}')
        w = right-left
        if x+w > atlas.width:
            x, y = 0, y+344
        assert y+342 <= atlas.height
        atlas.paste(frame.crop((left,0,right,342)), (x,y))
        frames.append([x,y,w,left,shift])
        x += w+2
    page.close()
    atlas.crop((0,0,atlas.width,y+342)).save(cache.with_suffix('.tmp.webp'), quality=94, method=3)
    cache.with_suffix('.tmp.webp').replace(cache)
    positions.write_text(json.dumps(frames)+'\n')
    print(f'{count} frames, {cache.stat().st_size/1e6:.1f} MB, {cache}', flush=True)


class Preview(SimpleHTTPRequestHandler):
    def end_headers(self):
        if INDEX.exists() and SHEET.exists():
            self.send_header('X-Local-Dance', 'overlay.json')
        if VRM_READY:
            self.send_header('X-Local-VRM', 'live')
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def translate_path(self, path):
        if path.startswith('/dashboard/vrm/') and (name := path.removeprefix('/dashboard/vrm/')) in VRM_ASSETS:
            return str(VRM / name)
        for file in (SHEET, INDEX):
            if path == f'/dashboard/{file.name}':
                return str(file)
        return super().translate_path(path)


def export_economy():
    econ = json.loads((ROOT / 'data/interim/econ_explorer_outputs.json').read_text())
    # The main site lists the full-treaty endpoint but only plots the other two RoW paths.
    with (ROOT / 'outputs/psi_trajectories.csv').open(newline='') as f:
        full = {int(r['year']): float(r['psi']) for r in csv.DictReader(f)
                if r['scenario'] == 'plan_a_row_full_treaty' and r['elite_mode'] == 'exact' and r['band'] == 'central'}
    cuts = {}
    for cut, plan, last in [('A', 'plan_a', 2040), ('D', 'default_world', 2032)]:
        us = {r['year']: r for r in econ[f'{plan}_us']['rows']}
        row = {r['year']: r for r in econ[f'{plan}_row']['rows']}
        cuts[cut] = {}
        for year in range(2025, last + 1):
            r, abroad = us[year], row[year]
            gdp = r['Y'] / 1e12
            # Interpolate dollar amounts, not GDP times an independently interpolated share.
            values = dict(
                trillion=gdp,
                wages=gdp * (r['human_cog_share'] + r['human_phys_share']),
                automation=gdp * (r['ai_share'] + r['robot_share']),
                capital=gdp * r['capital_share'],
                row_trillion=abroad['Y'] / 1e12,
                row_wages=abroad['Y'] / 1e12 * (abroad['human_cog_share'] + abroad['human_phys_share']),
            )
            if cut == 'A':
                aid = abroad['foreign_aid_in_us'] + abroad['foreign_aid_in_china']
                values.update(
                    # A typical adult: the share in work times a physical worker's wage, as in the PSI runs.
                    typical_pay=r['wp'] * r['participation_rate'], row_typical_pay=abroad['wp'] * abroad['participation_rate'],
                    # The median adult earns a physical worker's wage while most adults work, then nothing.
                    median_pay=r['wp'] if r['participation_rate'] >= 0.5 else 0.0,
                    row_median_pay=abroad['wp'] if abroad['participation_rate'] >= 0.5 else 0.0,
                    dividend=r['ubi_per_person'], row_aid=aid / abroad['WorkingAgePop'],
                    row_dividend=abroad['ubi_per_person'],
                    row_automation=values['row_trillion'] * (abroad['ai_share'] + abroad['robot_share']),
                    row_capital=values['row_trillion'] * abroad['capital_share'],
                    participation=r['participation_rate'] * 100,
                    row_participation=abroad['participation_rate'] * 100,
                    row_full_psi=round(full[year] / full[2025], 4),
                    # Dividends are redistributed GDP, so the stack shows them instead of the AI and capital income that funds them.
                    handouts=r['ubi_per_person'] * r['WorkingAgePop'] / 1e12,
                    # The RoW dividend includes US and Chinese aid, which is not RoW GDP.
                    row_handouts=(abroad['ubi_per_person'] * abroad['WorkingAgePop'] - aid) / 1e12,
                    row_aid_total=aid / 1e12,
                )
                for p in ['', 'row_']:
                    assert values[p + 'wages'] + values[p + 'handouts'] <= values[p + 'trillion'], (year, p)
            else:
                values.update(participation=r['participation_rate'] * 100)
            cuts[cut][year] = values
    (DOCS / 'dashboard/economy.json').write_text(json.dumps(cuts, indent=2, allow_nan=False) + '\n')


def render(browser, url, cut, dancer, track=None):
    page = browser.new_page(viewport={'width': 730, 'height': 720})
    page.on('pageerror', lambda error: print(error, flush=True))
    if not dancer:
        dancer = 'vrm'
    hd = '&hd' if dancer == 'claudia' or (dancer == 'vrm' and VRM_READY) else ''
    page.goto(f'{url}/dashboard/?cut={cut}&paused&dancer={dancer}{hd}')
    page.wait_for_function('window.movie !== undefined', timeout=8000)
    if page.locator('#dance').input_value() != dancer:
        raise RuntimeError(f'Could not load {dancer}: {page.locator("#status").text_content()}')
    frames, fps = page.evaluate('[movie.frames, movie.fps]')
    if track:
        # Videos for posting may use a local song; the site itself only ships the built-in loop.
        audio_args = ['-i', str(track)]
    else:
        audio = OUT / 'dance.f32'
        audio.write_bytes(base64.b64decode(page.evaluate('movie.audio()')))
        audio_args = ['-f', 'f32le', '-ar', '44100', '-ac', '1', '-i', str(audio)]
    target = OUT / f'instability-2040-{cut}.mp4'
    if dancer != 'chika':
        target = OUT / 'watch' / f'{dancer}-{cut.lower()}{"-" + track.stem if track else ""}.mp4'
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
    mode.add_argument('--bake-vrm', action='store_true')
    mode.add_argument('--cut', choices=['A', 'R', 'D'])
    mode.add_argument('--serve', type=int, metavar='PORT')
    mode.add_argument('--key', type=Path, metavar='GREEN_SCREEN')
    parser.add_argument('--track', type=Path, help='local audio for exported videos only')
    cast = parser.add_mutually_exclusive_group()
    for name in ['original', 'claudia', 'vrm', 'chika']:
        cast.add_argument(f'--{name}', dest='dancer', action='store_const', const=name)
    args = parser.parse_args()
    if args.data_only:
        export_economy()
    else:
        OUT.mkdir(exist_ok=True, parents=True)
        if args.key:
            key_dance(args.key)
            raise SystemExit
        handler = partial(Preview, directory=str(DOCS))
        if args.serve:
            with ThreadingHTTPServer(('127.0.0.1', args.serve), handler) as preview:
                print(f'http://localhost:{args.serve}/dashboard/', flush=True)
                preview.serve_forever()
        # The offline data pipeline and preview server do not need a browser.
        from playwright.sync_api import sync_playwright

        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server, sync_playwright() as pw:
            Thread(target=server.serve_forever, daemon=True).start()
            browser = pw.chromium.launch(executable_path=shutil.which('google-chrome'))
            url = f'http://127.0.0.1:{server.server_port}'
            if args.bake_vrm:
                bake_vrm(browser, url)
            else:
                for cut in args.cut or 'ARD':
                    render(browser, url, cut, args.dancer, args.track)
            browser.close()
            server.shutdown()
