// The Chika dance chorus (from an Online Sequencer MIDI, see song.js) re-voiced as synth pop at 178 BPM,
// the tempo the 3D dance was captured at. One sample clock for playback and export.
import { notes } from './song.js'

export const rate = 44100, seconds = 22, bpm = 178, beats = seconds * bpm / 60

export function score() {
  const n = rate * seconds, beat = 60 / bpm, tau = 2 * Math.PI
  const bus = () => new Float32Array(n)
  const drums = bus(), pumped = bus(), lead = bus(), dry = bus()
  let seed = 79
  const noise = () => ((seed = seed * 16807 % 2147483647) / 1073741824 - 1)
  const hz = pitch => 440 * 2 ** ((pitch - 69) / 12)

  // Write `wave(t)` into `out` from beat `start` for `length` beats, with a short attack and release.
  function add(out, start, length, volume, wave, release = .01) {
    const first = Math.round(start * beat * rate)
    const count = Math.min(Math.round(length * beat * rate), n - first)
    for (let j = 0; j < count; j++) {
      const t = j / rate, env = Math.min(1, t / .004, (count - j) / (release * rate))
      out[first + j] += env * volume * wave(t)
    }
  }
  const saw = (f, t, k = 10) => { let s = 0; for (let h = 1; h <= k && h * f < 16000; h++) s += Math.sin(tau * h * f * t) / h; return s }
  const square = (f, t) => { let s = 0; for (let h = 1; h <= 9 && h * f < 16000; h += 2) s += Math.sin(tau * h * f * t) / h; return s }
  const supersaw = (f, t) => (saw(f * .993, t, 8) + saw(f, t, 8) + saw(f * 1.007, t, 8)) / 3
  const kick = t => Math.sin(tau * (46 * t + 9 * (1 - Math.exp(-35 * t)))) * Math.exp(-8 * t)
  const snare = t => (noise() * .6 + .5 * Math.sin(tau * 185 * t)) * Math.exp(-18 * t)

  for (const [voice, start, length, pitch, velocity] of notes) {
    const v = velocity / 127, f = hz(pitch), len = Math.max(length, .25)
    if (voice === 'drums') {
      if (pitch <= 36) add(drums, start, 1, .95, kick)
      else if (pitch === 38) { add(drums, start, .6, .32, snare); add(drums, start + .02, .3, .12, t => noise() * Math.exp(-30 * t)) }
      else if (pitch === 49) add(drums, start, 4, .12, t => noise() * Math.exp(-2.2 * t))
      else add(drums, start, .2, .1, t => Math.sin(tau * 1800 * t) * Math.exp(-60 * t))
    } else if (voice === 'bass') {
      // The MIDI bass sits an octave too low for small speakers.
      let y = 0
      add(pumped, start, len, .36 * (.6 + v), t => (y += .15 * (saw(f * 2, t, 6) - y)))
    } else if (voice === 'chords') {
      add(pumped, start, len, .05 + .12 * v, t => supersaw(f, t) * Math.exp(-2.5 * t), .03)
    } else if (voice === 'lead') {
      // Square lead with vibrato, doubled an octave up for sparkle.
      add(lead, start, len, .1 + .06 * v, t => {
        const g = f * (1 + .005 * Math.sin(tau * 5.5 * t) * Math.min(1, t * 6))
        return (square(g, t) + .25 * Math.sin(tau * 2 * g * t)) * Math.exp(-1.6 * t)
      }, .03)
    } else if (voice === 'flute') {
      add(lead, start, len, .07 + .05 * v, t => (Math.sin(tau * f * t) + .2 * Math.sin(tau * 2 * f * t)) * (1 + .1 * Math.sin(tau * 5 * t)), .05)
    } else if (voice === 'bell') {
      add(dry, start, Math.max(len, 1), .05 + .06 * v, t => Math.sin(tau * f * t + 1.5 * Math.exp(-6 * t) * Math.sin(tau * 3.5 * f * t)) * Math.exp(-5 * t))
    }
  }
  // Extra drive the MIDI lacks: offbeat open hats and sixteenth ticks across the whole chorus.
  for (let b = 0; b < Math.floor(beats); b++) {
    add(drums, b + .5, .25, .055, t => noise() * Math.exp(-40 * t))
    add(drums, b + .25, .1, .02, t => noise() * Math.exp(-90 * t))
    add(drums, b + .75, .1, .02, t => noise() * Math.exp(-90 * t))
  }

  // Sidechain pump on bass and chords after every beat, an eighth-note echo on the leads, then mix.
  const out = bus(), echo = Math.round(.5 * beat * rate)
  for (let j = 0; j < n; j++) {
    const phase = (j / rate) % beat
    const pump = 1 - .5 * Math.exp(-phase / .06)
    const delayed = j >= echo ? lead[j - echo] * .28 : 0
    out[j] = drums[j] + pump * pumped[j] + lead[j] + delayed + dry[j]
  }
  let peak = 0
  for (const v of out) peak = Math.max(peak, Math.abs(v))
  for (let j = 0; j < n; j++) out[j] = Math.tanh(1.3 * out[j] / peak) * .85
  return out
}
