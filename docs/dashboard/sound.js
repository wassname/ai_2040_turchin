// Original J-pop style loop at 178 BPM, the tempo the 3D dance was captured at. One sample clock for playback and export.
export const rate = 44100, seconds = 22, bpm = 178, beats = seconds * bpm / 60

export function score() {
  const n = rate * seconds, beat = 60 / bpm, tau = 2 * Math.PI
  const bus = () => new Float32Array(n)
  const drums = bus(), bass = bus(), pads = bus(), lead = bus(), sparkle = bus()
  let seed = 79
  const noise = () => ((seed = seed * 16807 % 2147483647) / 1073741824 - 1)
  const hz = pitch => 440 * 2 ** ((pitch - 69) / 12)

  // Write `wave(t)` into `out` from beat `start` for `length` beats, with a short attack and release.
  function add(out, start, length, volume, wave, release = .004) {
    const first = Math.round(start * beat * rate)
    const count = Math.min(Math.round(length * beat * rate), n - first)
    for (let j = 0; j < count; j++) {
      const t = j / rate, env = Math.min(1, t / .004, (count - j) / (release * rate))
      out[first + j] += env * volume * wave(t)
    }
  }
  // Band-limited saw and square from a few harmonics; detuned saws make a supersaw.
  const saw = (f, t, k = 10) => { let s = 0; for (let h = 1; h <= k && h * f < 16000; h++) s += Math.sin(tau * h * f * t) / h; return s }
  const square = (f, t) => { let s = 0; for (let h = 1; h <= 9 && h * f < 16000; h += 2) s += Math.sin(tau * h * f * t) / h; return s }
  const supersaw = (f, t) => (saw(f * .994, t, 8) + saw(f, t, 8) + saw(f * 1.006, t, 8)) / 3

  // Royal-road progression (IV–V–iii–vi), one chord per bar.
  const bars = Math.ceil(beats / 4)
  const chords = [[53, 65, 69, 72], [55, 67, 71, 74], [52, 64, 67, 71], [57, 64, 69, 72]]
  const hook = [
    [72, 74, 76, 0, 76, 74, 72, 69], [71, 72, 74, 0, 79, 0, 74, 72],
    [71, 0, 67, 71, 76, 0, 74, 71], [72, 0, 69, 72, 76, 79, 77, 76],
  ]
  const chorus = [
    [81, 0, 79, 81, 84, 0, 81, 79], [79, 0, 77, 79, 83, 0, 79, 77],
    [76, 0, 79, 0, 83, 81, 79, 76], [81, 0, 84, 0, 88, 86, 84, 81],
  ]
  for (let bar = 0; bar < bars; bar++) {
    const b0 = bar * 4, [root, ...chord] = chords[bar % 4]
    const intro = bar < 2, drop = bar >= 10
    // Drums: four-on-the-floor kick, clap and snare on 2 and 4, offbeat open hats, a fill into the drop.
    for (let i = 0; i < 4; i++) {
      if (!intro) add(drums, b0 + i, .9, .9, t => Math.sin(tau * (48 * t + 9 * (1 - Math.exp(-35 * t)))) * Math.exp(-9 * t))
      if (i % 2) add(drums, b0 + i, .5, intro ? .1 : .2, t => (noise() * .6 + .5 * Math.sin(tau * 190 * t)) * Math.exp(-20 * t))
      add(drums, b0 + i + .5, .2, intro ? .03 : .05, t => noise() * Math.exp(-45 * t))
      if (drop) add(drums, b0 + i + .25, .1, .02, t => noise() * Math.exp(-80 * t))
    }
    if (bar === 9) for (let k = 0; k < 8; k++) add(drums, b0 + 2 + k / 4, .2, .1 + k * .03, t => noise() * Math.exp(-30 * t))
    // Bass: octave-jumping eighths, filtered so it sits under the kick.
    if (!intro) for (let e = 0; e < 8; e++) {
      const f = hz(root - 12 + (e % 2 ? 12 : 0)); let y = 0
      add(bass, b0 + e / 2, .45, .32, t => (y += .12 * (saw(f, t, 6) - y)))
    }
    // Chords: sustained supersaw pads in the verse, offbeat stabs after the drop.
    for (const p of chord) {
      if (drop) for (let i = 0; i < 4; i++) add(pads, b0 + i + .5, .4, .075, t => supersaw(hz(p), t) * Math.exp(-3 * t))
      else add(pads, b0, 4, intro ? .05 : .045, t => supersaw(hz(p), t), .05)
    }
    // Lead: the hook from bar 2, an octave-higher chorus after the drop, with a slight vibrato.
    if (!intro) {
      const line = (drop ? chorus : hook)[bar % 4]
      line.forEach((p, e) => {
        if (!p) return
        const f = hz(p - (drop ? 12 : 0))
        add(lead, b0 + e / 2, .46, drop ? .13 : .11, t => square(f * (1 + .004 * Math.sin(tau * 5.5 * t)), t) * Math.exp(-2.5 * t))
      })
    }
    // Sparkle: sixteenth-note bell arpeggio in the drop.
    if (drop) for (let s = 0; s < 16; s++) {
      const f = hz(chord[s % 3] + 24)
      add(sparkle, b0 + s / 4, .25, .045, t => (Math.sin(tau * f * t) + .3 * Math.sin(tau * 2.76 * f * t)) * Math.exp(-14 * t))
    }
  }

  // Sidechain pump on pads and bass after every kick, echo on the lead, then mix and normalise.
  const out = bus(), echo = Math.round(.75 * beat * rate)
  for (let j = 0; j < n; j++) {
    const t = j / rate, b = t / beat, phase = (b % 1) * beat
    const pump = b < 8 ? 1 : 1 - .55 * Math.exp(-phase / .07)
    const delayed = j >= echo ? lead[j - echo] * .3 : 0
    out[j] = drums[j] + pump * (bass[j] + pads[j]) + lead[j] + delayed + sparkle[j]
  }
  let peak = 0
  for (const v of out) peak = Math.max(peak, Math.abs(v))
  for (let j = 0; j < n; j++) out[j] = Math.tanh(1.2 * out[j] / peak) * .85
  return out
}
