import { score, rate, seconds, beats } from './sound.js'
import { dashboard } from './scene.js'

const $ = selector => document.querySelector(selector)
const canvas = $('canvas'), ctx = canvas.getContext('2d')
const fps = 30, frames = fps * seconds, slider = $('#time')
const params = new URLSearchParams(location.search)
const width = canvas.width, height = canvas.height
if (params.has('hd')) {
  canvas.width *= 2; canvas.height *= 2
  ctx.scale(2,2)
}
const cuts = ['A','R','D']
let cut = cuts.includes(params.get('cut')) ? params.get('cut') : 'R'
let frame = 0, playing = false, music = true
const musicKey = 'instability-2040.music'
function showMusic() {
  $('#audio').setAttribute('aria-pressed', music)
  $('#audio').textContent = music ? 'Music on' : 'Music off'
}
try {
  music = localStorage.getItem(musicKey) !== 'off'
} catch (error) {
  console.warn('Music preference unavailable:', error)
}
showMusic()
const clock = new AudioContext()
let source, buffer, start, request, samples, localTrack, localDance, tiles, localRig, renderRig, travel
const sheet = new Image()
const cast = $('#dance'), hermes = new Image()
hermes.src = 'hermes.png'
await hermes.decode()
const get = async url => {
  const response = await fetch(url)
  if (!response.ok) throw Error(`${response.status}: ${url}`)
  if (url === 'economy.json') {
    localTrack = response.headers.get('X-Local-Track')
    localDance = response.headers.get('X-Local-Dance')
    localRig = response.headers.get('X-Local-VRM')
  }
  return response.json()
}
const draw = await Promise.all([get('../data/chart_data.json'), get('economy.json')])
  .then(([data, econ]) => dashboard(ctx, data, econ, $('#site').href.slice(8,-1)))
  .catch(err => { $('#status').textContent = err.message; throw err })
if (localTrack) {
  const track = await fetch(localTrack)
  buffer = await clock.decodeAudioData(await track.arrayBuffer())
}
if (localDance) {
  cast.add(new Option('Chika', 'chika'))
}
if (localRig) cast.add(new Option('Claudia 3D + Hermes', 'vrm'), 0)
cast.value = params.get('dancer') || ''
if (!cast.value) cast.value = localRig ? 'vrm' : 'claudia'
async function loadCast() {
  if (cast.value === 'vrm' && !renderRig) {
    const status = $('#status')
    status.hidden = false
    status.textContent = 'Loading Claudia 3D…'
    try {
      if (localRig === 'cached' && !params.has('hd') && !params.has('live')) {
        // The race costume differs, so each path has its own baked sheet.
        const baked = {}
        for (const path of ['slow', 'race']) {
          const sprites = new Image()
          sprites.src = `dance-${path}.webp`
          const [positions] = await Promise.all([get(`dance-${path}.json`), sprites.decode()])
          if (positions.length !== frames) throw Error('Incomplete 3D dance')
          baked[path] = [sprites, positions]
        }
        travel = i => baked.slow[1][i][4]
        renderRig = (c,i,race) => {
          const [sprites,positions] = baked[race ? 'race' : 'slow']
          const [x,y,w,left] = positions[i]
          c.drawImage(sprites,x,y,w,342,left,347,w,342)
        }
      } else {
        const rig = await import('./vrm/rig.js')
        renderRig = rig.renderRig
        travel = rig.travel
      }
      status.hidden = true
    } catch (err) {
      status.textContent = `3D unavailable: ${err.message}. Select Claudia 2D to continue.`
      cast.value = 'claudia'
      console.error(err)
    }
  }
  if (cast.value !== 'chika' || tiles) return
  sheet.src = 'overlay.webp'
  const [index] = await Promise.all([get(localDance), sheet.decode()])
  if (index.frames.length !== seconds * 12) throw Error('Incomplete dance overlay')
  tiles = index
}
$('#status').hidden = true
await loadCast()
const danceBeats = localTrack ? seconds * 178 / 60 : beats

function drawClip() {
  if (cast.value === 'vrm') return renderRig?.(ctx, frame, cut === 'D')
  if (!tiles) return
  const [x,y,w,left] = tiles.frames[Math.floor(frame * 12 / fps)]
  const scale = width / tiles.width
  ctx.imageSmoothingQuality = 'high'
  ctx.drawImage(sheet,x,y,w,tiles.height,left*scale,height-tiles.height*scale,w*scale,tiles.height*scale)
}
function paint(i,animate=playing) {
  frame = i
  const shift = cast.value === 'vrm' && travel ? travel(i) : 0
  draw(cut, i / frames, i * danceBeats / frames, cast.value, drawClip, hermes, shift, animate)
  slider.value = i
  $('output').value = `${(i / fps).toFixed(1)} / ${seconds}s`
}
function syncAudio() {
  source?.stop()
  source = null
  $('#tap').hidden = true
  if (!playing || !music) return
  if (clock.state !== 'running') {
    $('#tap').hidden = false
    clock.resume()
    return
  }
  if (!buffer) {
    samples ??= score()
    buffer = clock.createBuffer(1, samples.length, rate)
    buffer.copyToChannel(samples, 0)
  }
  source = clock.createBufferSource()
  source.buffer = buffer
  source.connect(clock.destination)
  start = clock.currentTime - frame / fps
  source.start(0, frame / fps)
}
function tick() {
  const now = source ? clock.currentTime : performance.now()/1000
  const i = Math.floor((now - start) * fps)
  if (i !== frame) paint(Math.min(i, frames - 1))
  if (i >= frames) play(true)
  else request = requestAnimationFrame(tick)
}
function play(on) {
  cancelAnimationFrame(request)
  playing = on
  if (!on) paint(frame)
  else if (frame === frames - 1) paint(0)
  syncAudio()
  if (on) {
    if (!source) start = performance.now()/1000 - frame / fps
    request = requestAnimationFrame(tick)
  }
  $('#play').textContent = on ? 'Pause' : frame === frames - 1 ? 'Replay' : 'Play'
}
function choose(id) {
  cut = id
  for (const key of cuts) $('#' + key).setAttribute('aria-pressed', key === cut)
  paint(frame)
}
// Start at the current frame, even when the browser unlocks sound mid-loop.
clock.onstatechange = () => { if (clock.state === 'running') syncAudio() }
$('#tap').onclick = () => clock.resume()
canvas.onclick = () => $('#tap').hidden ? play(!playing) : clock.resume()
$('#play').onclick = () => play(!playing)
slider.oninput = () => { frame = +slider.value; play(false) }
for (const key of cuts) $('#' + key).onclick = () => {
  choose(key)
  const url = new URL(location.href)
  url.searchParams.set('cut', key)
  history.replaceState(null, '', url)
}
cast.onchange = async () => {
  await loadCast()
  const url = new URL(location.href)
  url.searchParams.set('dancer', cast.value)
  history.replaceState(null, '', url)
  paint(frame)
}
$('#audio').onclick = () => {
  music = !music
  showMusic()
  play(playing)
  try {
    localStorage.setItem(musicKey, music ? 'on' : 'off')
  } catch (error) {
    console.warn('Music preference applies only to this page:', error)
  }
}
choose(cut)
if (!params.has('paused') && !matchMedia('(prefers-reduced-motion: reduce)').matches) play(true)
window.movie = {
  frames, fps,
  png(i) {
    if (playing) play(false)
    paint(i,true)
    return canvas.toDataURL().split(',')[1]
  },
  audio() {
    samples ??= score()
    const bytes = new Uint8Array(samples.buffer)
    let s = ''
    for (let i = 0; i < bytes.length; i += 16384) s += String.fromCharCode(...bytes.subarray(i, i + 16384))
    return btoa(s)
  },
}
