// Original bubblegum loop at 178 BPM, the tempo the 3D dance was captured at. One sample clock for playback and export.
export const rate = 44100, seconds = 22, beats = seconds * 178 / 60

export function score() {
  const out = new Float32Array(rate * seconds)
  const beat = 60 / 178, tau = 2 * Math.PI
  const sine = x => Math.sin(tau * x)
  let seed = 79
  const noise = () => ((seed = seed * 16807 % 2147483647) / 1073741824 - 1)
  function add(start, length, volume, wave) {
    const first = Math.round(start * beat * rate)
    const n = Math.min(Math.round(length * beat * rate), out.length - first)
    for (let j = 0; j < n; j++) {
      const env = Math.min(1, j / 130, (n - j) / 400)
      out[first + j] += env * volume * wave(j / rate)
    }
  }
  function note(t, pitch, len, vol, bass = false) {
    const hz = 440 * 2 ** ((pitch - 69) / 12)
    add(t, len, vol, s => {
      const phase = hz * s + .016 * sine(6 * s)
      return (sine(phase) + .32 * sine(2 * phase) + .15 * sine(3.01 * phase)) * Math.exp(-(bass ? 4 : 8) * s)
    })
  }
  const chords = [[41, 69, 72, 76], [43, 67, 71, 74], [40, 67, 71, 76], [45, 69, 72, 76]]
  const tune = [[81, 79, 76, 0, 72, 76, 81, 0], [83, 0, 79, 74, 0, 74, 76, 79],
    [76, 0, 83, 84, 83, 79, 76, 0], [81, 79, 76, 72, 0, 76, 79, 0]]
  for (let b = 0; b < Math.floor(beats); b++) {
    const bar = Math.floor(b / 4) % 4, [root, ...chord] = chords[bar]
    add(b, .8, .42, t => sine(52 * t + 2.6 * (1 - Math.exp(-42 * t))) * Math.exp(-14 * t))
    if (b % 2) add(b, .42, .21, t => (noise() + .36 * sine(180 * t)) * Math.exp(-23 * t))
    add(b + .5, .3, .1, t => noise() * Math.exp(-40 * t))
    note(b + .42, root + (b % 4 === 3 ? 12 : 0), .55, .25, true)
    for (const n of chord) note(b + .5, n - 12, .38, .061)
    for (let i = 0; i < 2; i++) {
      const n = tune[bar][2 * (b % 4) + i]
      if (n) note(b + i / 2, n - (b >= 16 && b < 32 ? 12 : 0), .49, .159)
      if (b >= 32 && b < 56) note(b + .25 + i / 2, chord[(b + i) % 3] + 12, .22, .065)
    }
  }
  return out
}
