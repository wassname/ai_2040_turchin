// The part of the Chika song the dance was choreographed to, played from a fan MIDI (see song.js)
// with chiptune voices at 178 BPM. One sample clock for playback and export.
import { notes } from './song.js'

export const seconds = 22, bpm = 178, beats = seconds * bpm / 60, rate = 44100

export function score() {
  const n = rate * seconds, beat = 60 / bpm, tau = 2 * Math.PI
  const out = new Float32Array(n), echo = new Float32Array(n)
  let seed = 79
  const noise = () => ((seed = seed * 16807 % 2147483647) / 1073741824 - 1)
  const hz = pitch => 440 * 2 ** ((pitch - 69) / 12)

  // Write `wave(t)` from beat `start` for `length` beats, with a short attack and release.
  function add(bus, start, length, volume, wave, release = .01) {
    const first = Math.round(start * beat * rate)
    const count = Math.min(Math.round(length * beat * rate), n - first)
    for (let j = 0; j < count; j++) {
      const t = j / rate, env = Math.min(1, t / .003, (count - j) / (release * rate))
      bus[first + j] += env * volume * wave(t)
    }
  }
  // Band-limited chiptune waves from a few harmonics, so high notes do not alias.
  const square = (f, t) => { let s = 0; for (let h = 1; h <= 11 && h * f < 15000; h += 2) s += Math.sin(tau * h * f * t) / h; return s }
  const triangle = (f, t) => { let s = 0, sign = 1; for (let h = 1; h <= 9 && h * f < 15000; h += 2, sign = -sign) s += sign * Math.sin(tau * h * f * t) / (h * h); return s }
  const saw = (f, t) => { let s = 0; for (let h = 1; h <= 8 && h * f < 15000; h++) s += Math.sin(tau * h * f * t) / h; return s }

  for (const [voice, start, length, pitch, velocity] of notes) {
    const v = velocity / 127, f = hz(pitch), len = Math.max(length, .2)
    if (voice === 'drums') {
      if (pitch <= 36) add(out, start, 1, .8, t => Math.sin(tau * (50 * t + 8 * (1 - Math.exp(-40 * t)))) * Math.exp(-9 * t))
      else if (pitch === 38) add(out, start, .6, .26, t => (noise() * .55 + .5 * Math.sin(tau * 200 * t)) * Math.exp(-20 * t))
      else if (pitch === 49) add(out, start, 3, .08, t => noise() * Math.exp(-2.5 * t))
      // Claves and wood blocks: the "cute" ticks.
      else add(out, start, .25, .16, t => Math.sin(tau * (pitch >= 76 ? 2400 : 1700) * t) * Math.exp(-45 * t))
    } else if (voice === 'bass') {
      // Plucked bass: a sine sub for weight plus a triangle an octave up so small speakers hear it.
      add(out, start, len, .3 + .15 * v, t => (Math.sin(tau * f * 2 * t) + .6 * triangle(f * 4, t)) * Math.exp(-4 * t))
    } else if (voice === 'triangle') {
      // The 8-bit triangle carries the vocal line; a little vibrato and echo make it sing.
      add(echo, start, len, .3 + .2 * v, t => triangle(f * (1 + .006 * Math.sin(tau * 6 * t) * Math.min(1, t * 5)), t), .03)
    } else if (voice === 'guitar') {
      add(out, start, len, .06 + .08 * v, t => (saw(f, t) + .3 * square(2 * f, t)) * Math.exp(-5 * t))
    } else if (voice === 'mallet') {
      // Xylophone, vibraphone and harp: bright, fast-decaying bells.
      add(out, start, Math.max(len, .8), .1 + .1 * v, t => (Math.sin(tau * f * t) + .4 * Math.sin(tau * 4 * f * t) * Math.exp(-18 * t)) * Math.exp(-7 * t))
    } else if (voice === 'flute') {
      add(echo, start, len, .1 + .08 * v, t => (Math.sin(tau * f * t) + .15 * Math.sin(tau * 2 * f * t)) * (1 + .08 * Math.sin(tau * 5 * t)), .05)
    } else if (voice === 'pad') {
      add(out, start, len, .05, t => saw(f, t) * .5, .1)
    }
  }
  // Extra drive the MIDI lacks: a hat on every beat, ticks between, and a clap on every other beat.
  for (let b = 0; b < Math.floor(beats); b++) {
    add(out, b, .3, .07, t => noise() * Math.exp(-35 * t))
    add(out, b + .5, .15, .03, t => noise() * Math.exp(-70 * t))
    if (b % 4 === 2) add(out, b, .4, .12, t => noise() * (Math.exp(-25 * t) + .6 * Math.exp(-25 * Math.max(0, t - .012))))
  }
  const delay = Math.round(beat * rate)
  for (let j = 0; j < n; j++) out[j] += echo[j] + (j >= delay ? .25 * echo[j - delay] : 0)
  // Match the loudness of a mastered pop track: set the RMS, then soft-clip the peaks.
  let power = 0
  for (const x of out) power += x * x
  const gain = .3 / Math.sqrt(power / n)
  for (let j = 0; j < n; j++) out[j] = Math.tanh(gain * out[j]) * .95
  return out
}
