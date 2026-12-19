// Original cel-style dancer. Coordinates pivot at the hips; all motion follows the score.
const navy = '#241c39', shade = '#473d65', mint = '#48edc6', teal = '#169d9d'
const black = '#141322', pleat = '#312d46'
const cream = '#fff9e8', peach = '#ffdfc5', rust = '#bd3450'
const hair = '#9864ee', shadow = '#5836a8', shine = '#dfb8ff', gold = '#ffcb42'
const tau = 2 * Math.PI
const paths = new Map()

// Count, stage position, cumulative turns. Hold a profile before pushing off.
const marks = [
  [0,365,0], [3,172,-.18], [5,155,0], [10,155,0], [12,192,.23],
  [15,331,1], [17,404,1.24], [20,549,1], [23,552,1], [26,470,.5],
  [28,378,0], [31,315,0], [34,193,-.25], [37,160,0], [39,160,0],
  [43,365,1], [46,514,1.25], [49,554,1], [52,482,.5], [55,365,0],
  [58,365,0], [61,365,-1], [64,365,-1],
]
function pose(count) {
  const i = marks.findIndex(([at]) => at >= count)
  const [start,x,yaw] = marks[Math.max(0,i-1)]
  const [end,x1,yaw1] = marks[i]
  const t = (count-start)/(end-start || 1), u = t*t*(3-2*t)
  return [x+(x1-x)*u, tau*(yaw+(yaw1-yaw)*u)]
}

function cue(t, start, end, ramp) {
  const u = Math.max(0, Math.min(1, (t-start)/ramp, (end-t)/ramp))
  return u*u*(3-2*u)
}

export function dance(c, b, progress, [x,y], broken, hermes) {
  const claudia = Boolean(hermes)
  const count = progress*64
  const [center] = pose(count)
  const beat = Math.cos(tau*b)
  // A tiny copy catches the moving US data point and rides it through the turn.
  const ride = cue(count,13,57,1.4)
  if (ride) {
    c.save()
    c.beginPath(); c.rect(0,0,730,670); c.clip()
    if (broken) {
      // The model ran out of graph. Gravity still works.
      const coast = cue(count,47.5,60,1.2), fall = Math.max(0,(count-49)/2.5)
      c.translate(x+43*coast-86*fall,y-12+615*fall*fall)
      if (coast>.6 && fall<.22) {
        c.fillStyle=navy; c.font='bold 24px monospace'; c.textAlign='left'; c.fillText('?',21,claudia ? -16 : -45)
      }
      c.rotate(-tau*fall)
    } else {
      c.translate(x,y-6-ride*8)
      c.rotate(.13*Math.sin(Math.PI*b))
    }
    const size = ride * (claudia ? Math.min(.21,(y-126)/300) : .24)
    c.scale(size,size)
    c.beginPath(); c.roundRect(-74,-7,148,14,7)
    c.fillStyle=gold; c.fill(); c.strokeStyle=navy; c.lineWidth=5; c.stroke()
    c.translate(-365,-658+8-28*Math.max(0,-beat))
    perform(c,b,56,claudia)
    c.restore()
  }

  // Peek over the stage edge opposite the soloist, never over the readouts.
  for (const [start,side] of [[6,1],[21,-1],[36,1],[52,-1]]) {
    if (hermes && (start===6 || start===36)) continue
    const pop = cue(count,start,start+3.2,.75)
    if (!pop) continue
    c.save()
    c.beginPath(); c.rect(230,550,268,120); c.clip()
    c.translate(365+side*85,686-76*pop+3*beat)
    if (hermes) {
      c.scale(side,1); c.rotate(.19+.11*Math.sin(Math.PI*b))
      c.drawImage(hermes,-28,-1,56,61)
    } else {
      c.scale(-side*.51,.51); c.translate(-365,-347)
      perform(c,b+.25,56,false,1)
    }
    c.restore()
  }
  const peace = cue(count,5,10,.95), shades = cue(count,28,32,.75)
  const heart = cue(count,46.8,50,.62)
  c.save()
  if (claudia) {
    c.translate(365+(center-365)*.15,24)
    c.scale(.93,.97); c.translate(-center,19)
  } else c.translate((365-center)*(.34+.46*heart),24)
  perform(c,b,count,claudia,peace,shades,heart)
  c.restore()
}

function perform(c,b,count,claudia,first=0,second=0,heart=0) {
  const [center,yaw] = pose(count)
  const [oldX,oldYaw] = pose(Math.max(0,count-.42))
  const spin = Math.min(1,Math.abs(yaw-oldYaw)), travel = (center-oldX)/32
  const forward = Math.cos(yaw), lateral = Math.sin(yaw), profile = Math.abs(lateral)
  const step = Math.sin(Math.PI*b), sway = Math.cos(Math.PI*b)
  const beat = Math.cos(tau*b), wave = Math.sin(tau*b)
  const move = Math.floor(count/4) % 8, turn = Math.cos(Math.PI*b/2)
  function shape(d,fill,stroke=navy,w=2.4) {
    if (!paths.has(d)) paths.set(d,new Path2D(d))
    const p=paths.get(d)
    if (fill) {c.fillStyle=fill;c.fill(p)}
    if (stroke) {c.lineWidth=w;c.strokeStyle=stroke;c.stroke(p)}
  }
  function ellipse(x,y,rx,ry,fill,stroke=null,w=2) {
    c.beginPath(); c.ellipse(x,y,rx,ry,0,0,tau)
    c.fillStyle=fill; c.fill()
    if (stroke) {c.lineWidth=w;c.strokeStyle=stroke;c.stroke()}
  }
  function at(x,y,r,fn,sx=1,sy=1) {
    c.save();c.translate(x,y);c.rotate(r);c.scale(sx,sy);fn();c.restore()
  }
  const star = 'M0 -10 L2.8 -3 10 -3 4 1 6 9 0 5 -6 9 -4 1 -10 -3 -2.8 -3Z'
  const streak = '#329dff', lipstick = '#ff7025', bob = '#0a1740', gloss = '#254fa3'
  const shirt = claudia ? '#c4d9f4' : black
  const satin = '#1465ff', light = '#31baff', seam = '#193695', trim = '#a2f5ff'
  function fabric(d) {
    shape(d,shirt)
    if (!claudia) return
    c.save(); c.clip(paths.get(d))
    for (let x=-25;x<=25;x+=5) {
      c.fillStyle='#7294bd'; c.fillRect(x,-72,2,110)
      c.fillStyle='white'; c.fillRect(x+2,-72,1,110)
    }
    c.restore(); shape(d,null)
  }
  function clipStar() {
    shape('M0 -11 L3 -7 8 -8 7 -3 11 0 7 3 8 8 3 7 0 11 -3 7 -8 8 -7 3 -11 0 -7 -3 -8 -8 -3 -7Z','#5edfff',bob,1.3)
  }
  const sparkle = 'M0 -13 Q1 -1 10 0 Q1 1 0 13 Q-1 1 -10 0 Q-1 -1 0 -13'
  const jump = Math.max(0,-beat)**2 * (move===5 ? 21 : 8)
  const close = first+second+heart
  const hip = (.18*sway+.07*wave)*(1-spin)*(1-close)
  const dx = (1-spin*.72)*(21*sway+6*turn)*(1-.8*close), bounce = 5*beat - jump
  const lean = ((.16*step + (move===6 ? .38 : .12)*turn)*(1-spin) + .16*travel - hip*.7)*(1-.72*close)
  const width = 1 - .33*profile
  const hairSwing = 5*Math.sin(Math.PI*b-.65) + 2*wave + 11*(yaw-oldYaw) - 5*travel
  const hairLift = 2*Math.sin(tau*b-.9) - 4*spin
  function bobEnds() {
    // Let the ends swing free while the roots stay attached to the temples.
    for (const s of [-1,1]) at(0,0,0,()=>{
      const x = s*hairSwing, y = hairLift - Math.abs(x)*.22
      c.beginPath(); c.moveTo(30,-13)
      c.bezierCurveTo(34,3,33+x,24+y,27+x,37+y)
      c.quadraticCurveTo(37+x,37+y,49+x,32+y)
      c.bezierCurveTo(43+x,17+y,49,0,42,-20)
      c.fillStyle=bob; c.fill()
      c.beginPath(); c.moveTo(41,-6); c.quadraticCurveTo(41,12,42+x,26+y)
      c.strokeStyle=gloss; c.lineWidth=2; c.stroke()
      c.beginPath(); c.moveTo(38,5); c.quadraticCurveTo(38,18,37+x,30+y)
      c.strokeStyle=streak; c.lineWidth=.9; c.stroke()
    },s)
  }
  const facing = lateral>0 ? 1 : -1
  function leg(side) {
    const kick = Math.max(0,side*sway)**2
    const stride = 29*forward + 36*lateral*step + 18*travel*step
    const x = side*(stride+kick*(move%2 ? 43 : 17)*forward) - dx - 27*kick*lateral
    const y = 122-bounce-40*kick-jump-19*spin*(side===1)
    const knee = x*.47 + 9*side*forward + 11*step + 20*lateral
    c.beginPath();c.moveTo(14*side*forward,4);c.lineTo(knee,57-12*kick);c.lineTo(x,y)
    c.strokeStyle=navy;c.lineWidth=20;c.stroke();c.lineWidth=14;c.strokeStyle=claudia ? peach : cream;c.stroke()
    at(x,y,side*kick*.24,()=>{
      if (claudia) {
        shape('M-9 -9 H9 V-5 H-9Z',satin,navy,1.6)
        shape('M-10 -4 Q0 3 9 -3 C24 -3 27 4 23 10 H-10Z',satin)
        shape('M-10 6 H24 L23 11 H-10Z',cream,navy,1.8)
        shape('M9 1 L16 2',null,trim,1.8)
        return
      }
      shape('M-10 -9 L9 -9 10 -4 Q27 1 24 10 L-11 10Z',black)
      shape('M-11 5 L24 5 24 11 -11 11Z',shade)
      shape('M-3 -5 L5 -5',null,cream,2)
    },profile>.52 ? facing : side*Math.sign(forward))
  }
  function ponytail() {
    const dir = Math.tanh(3*(forward-lateral))
    const swing = dir*(-.34+.35*step-.16*wave) + .42*travel+.56*(yaw-oldYaw)
    at(30*forward-23*lateral,-26,swing,()=>{
      shape('M-6 2 C-4 -29 36 -19 34 15 S19 55 42 70 Q23 72 14 53 L17 66 Q-3 54 2 26Z',hair)
      shape('M0 3 Q17 -7 14 24 Q10 49 30 66 Q19 59 15 52 L17 62 Q1 47 4 25Z',shadow,null)
      shape('M13 -8 Q28 -6 28 12 L23 9 Q22 -2 13 -8',shine,null)
      ellipse(0,1,8,12,mint,navy)
    },dir,1+spin*.32)
  }
  function wing() {
    shape('M0 5 Q-5 -6 8 -10 L25 -20 Q26 -10 16 -6 L22 -7 Q20 0 11 1 L16 2 Q10 10 0 5Z',cream,navy,2)
    shape('M1 0 L16 -10 10 -4 14 -4 2 4Z',gold,null)
  }
  function bow() {
    for (const s of [-1,1]) at(0,0,0,()=>{
      shape('M1 -2 Q16 -15 17 -7 L17 7 Q16 12 1 3Z',gold,navy,2)
      shape('M3 0 L13 -3 7 1 14 4Z','#dc7a26',null)
    },s)
    ellipse(0,0,4.5,5,'#fff081',navy,1.8)
  }
  function profileHead() {
    shape('M-37 17 Q-58 -33 -14 -47 Q34 -58 41 -13 L35 19 15 30 -12 38 -42 36Z',shadow)
    shape('M-19 9 Q-18 -22 32 -24 L36 4 43 12 37 15 Q32 40 15 37 Q-12 34 -19 9Z',peach)
    ellipse(14,18,8,3,'#ff9e91')
    ellipse(23,6,7,11,navy);ellipse(24,10,5,5,claudia ? '#7294a5' : teal);ellipse(25,2,2.6,3,cream)
    shape('M15 1 Q22 -9 30 -2 L34 -5',null,navy,3)
    if (claudia) {
      shape('M25 22 L31 22 33 21 36 21 Q32 28 25 22Z',lipstick,'#aa402a',.8)
      shape('M-38 32 C-61 -8 -42 -49 -7 -49 Q32 -52 43 -11 L30 -10 27 -17 27 -10 11 -10 Q10 13 3 35 Q-23 40 -38 32Z',bob)
      shape('M-39 -16 Q-25 -41 16 -36 L-10 -29 -8 -33Z',gloss,null)
      if (facing>0) {
        at(-6,-13,.1,clipStar)
        shape('M-4 8 Q2 25 20 25',null,bob,2);ellipse(20,25,4,2.4,bob)
      } else shape('M-3 -47 Q21 -38 19 -10 H9 Q12 -38 -3 -47',streak,null)
      return
    }
    shape('M26 23 Q31 26 35 22',null,rust,2)
    shape('M-40 31 Q-61 -36 -14 -47 Q33 -58 43 -12 L34 -18 41 -6 Q18 -10 16 -23 L1 14 -7 4 -13 28 -24 19 -31 30Z',hair)
    shape('M-34 -20 Q-16 -44 18 -34 L-5 -29 -6 -32Z',shine,null)
    shape('M-23 0 Q-26 -41 -4 -48',null,navy,7)
    at(-28,2,.1*step,wing,-1.28,1.2)
    ellipse(-16,6,17,19,navy);ellipse(-16,6,14,16,mint);ellipse(-16,6,10,12,teal)
    at(-16,6,.24,()=>shape(star,cream,null),.75,.75)
    at(10,-12,.14,()=>shape(star,'#ffe663',navy,1.6))
  }
  function face() {
    if (claudia && forward<-.48) {
      shape('M-44 32 C-59 -79 58 -79 44 32 Q0 42 -44 32Z',bob)
      shape('M-38 -18 Q-6 -39 38 -18 L21 -13 20 -18 -1 -14 -3 -19 -18 -13Z',gloss,null)
      bobEnds()
      shape('M-40 27 Q-5 33 39 25 Q8 37 -40 27',gloss,null)
      return
    }
    if (forward<-.48) {
      shape('M-42 23 C-63 -77 60 -75 43 23 L45 37 22 30 17 39 -18 35 -22 26 -44 36Z',hair)
      shape('M-39 -2 Q-35 29 -20 19 L-14 27 19 18 34 4 39 30 21 24 15 35 -17 31 -21 22 -39 30Z',shadow,null)
      shape('M-43 6 C-44 -69 45 -68 43 6',null,navy,7)
      for (const s of [-1,1]) {
        at(s*45,2,.1*step,wing,s)
        ellipse(s*41,6,8,16,mint,navy)
      }
      ponytail()
      return
    }
    if (!claudia) ponytail()
    if (forward<.54) {
      at(0,0,0,profileHead,facing)
      return
    }
    if (claudia) shape('M-45 32 C-55 -31 -33 -50 0 -50 Q56 -50 45 32 Q0 42 -45 32Z',bob)
    else shape('M-43 21 C-59 -14 -37 -52 1 -49 Q52 -49 43 18 L49 34 22 29 -22 34 -47 36Z',shadow)
    shape('M-38 -8 Q-41 26 -14 36 Q0 43 14 36 Q40 25 38 -9 L24 -34 -25 -34Z',peach)
    if (!claudia) shape('M-36 2 Q-16 -1 -9 -9 L-12 2 Q10 -1 16 -12 L35 8 33 -27 -30 -24Z','#f7ad90',null)
    for (const side of [-1,1]) at(16*side,9,0,()=>{
      ellipse(6,12,8,3,'#ff9e91')
      if (heart>.5) {
        shape('M-10 1 Q-10 -9 0 -4 Q9 -10 10 0 Q10 5 0 12 Q-10 6 -10 1','#ff4167',navy,1.8)
        ellipse(-5,-1,2,2,cream)
      } else if (first>.5) {
        ellipse(0,0,10,12,navy)
        at(0,0,side*b,()=>shape(star,gold,null),.95+.1*wave,.95+.1*wave)
      } else if (b%4>3.7 || (move===3 && side===1) || (move===5 && beat>0)) {
        shape('M-9 3 Q0 -8 10 2 L13 0',null,navy,3.5)
      } else {
        ellipse(0,0,9,11,cream);ellipse(.5,0,7.5,10.5,navy)
        ellipse(0,4,5.5,5.5,claudia ? '#7294a5' : teal);ellipse(0,-1,3,6,navy)
        ellipse(-2,-4,3,3,cream);ellipse(3,5,1.8,1.8,cream)
        if (claudia) shape('M-10 -4 Q-3 -14 8 -10 L15 -13 9 -6 Q0 -12 -10 -4',bob,bob,1.6)
        else shape('M-9 -5 Q-3 -14 9 -9 L13 -12 10 -6',navy,navy,2)
      }
      shape('M-6 -15 Q1 -19 7 -16',null,claudia ? bob : shadow,1.8)
    },side)
    if (claudia) {
      for (const s of [-1,1]) for (const [x,y] of [[4,16],[8,19],[12,17],[16,21],[20,19]]) ellipse(s*x,y,.9,.8,'#b9765f')
      at(0,24,0,()=>{
        shape('M-10 -2 L-3 -2.6 0 -1.3 3 -2.6 10 -2 Q0 10 -10 -2Z',lipstick,'#ae392a',.85)
        shape('M-7 -1 Q0 .5 7 -1 Q0 6 -7 -1',rust,null)
        shape('M-7 -1 Q0 0 7 -1 Q0 3 -7 -1','white',null)
      },1,.88+.33*beat)
      shape('M-43 32 C-56 -25 -32 -50 0 -50 C39 -50 53 -22 43 32 L29 35 Q35 9 30 -11 L17 -10 14 -18 14 -10 0 -10 -2 -16 -3 -10 -15 -10 -16 -15 -17 -10 -30 -11 Q-35 14 -29 35Z',bob,bob)
      shape('M-42 -17 Q-20 -39 30 -30 L40 -20 22 -24 23 -20 8 -24 7 -21 -7 -25 -14 -21 -16 -24Z',gloss,null)
      shape('M-5 -49 Q-29 -42 -30 -10 H-20 Q-20 -40 -5 -49',streak,null)
      shape('M-27 -22 L-20 -25 -20 -21 -28 -18Z',trim,null)
      shape('M-8 -46 Q-24 -35 -25 -15 M-15 -26 L-12 -32 M-9 -27 L-7 -31',null,trim,1.1)
      shape('M-16 -10 L-14 -22 -13 -10 M-3 -10 L-2 -21 0 -10 M15 -10 L13 -23 18 -10',gloss,null)
      bobEnds()
      at(33,-16,.2,clipStar)
      shape('M38 7 Q34 23 15 25',null,bob,2.1); ellipse(15,25,4,2.5,bob)
    } else {
      at(0,23,0,()=>{
        shape('M-7 -1 Q0 1 7 -1 Q0 15 -7 -1',rust,navy,1.8)
        ellipse(0,4,2.8,1.7,'#ffa49f')
      },1, .72+.28*beat)
      shape('M-40 21 Q-60 -38 -12 -47 Q29 -58 43 -21 L42 27 Q33 17 29 -4 Q21 -7 15 -20 Q12 -7 -9 -3 L-4 -15 Q-13 -5 -28 -5 L-31 14 -35 9 -37 25Z',hair)
      shape('M-40 -15 Q-23 -40 10 -38 Q-12 -37 -26 -22 L-26 -26 -36 -13Z',shine,null)
      shape('M-18 -22 L-12 -29 M-10 -22 L-5 -29',null,cream,3)
      shape('M-43 -2 C-49 -69 44 -68 43 -3',null,navy,7)
      for (const s of [-1,1]) at(41*s,5,.1*s,()=>{
        at(6,-2,.1*step,wing)
        ellipse(0,0,8,16,navy);ellipse(3,0,7,13,mint,navy);ellipse(4,0,3,7,teal)
      },s)
    }
    if (second) at(0,6-36*(1-second),-.08,()=>{
      shape('M-37 -7 H37 V-2 H33 V6 H29 V11 H24 V15 H10 V11 H6 V5 H3 V0 H-3 V5 H-6 V11 H-10 V15 H-24 V11 H-29 V6 H-33 V-2 H-37Z',black,null)
      for (const s of [-1,1]) at(18*s,0,0,()=>{
        shape('M-9 -3 H-5 V1 H-1 V5 H-5 V1 H-9Z M0 -3 H4 V1 H8 V5 H4 V1 H0Z',cream,null)
      })
    })
    if (claudia) return
    at(26,-15,.3,()=>shape(star,'#ffe663',navy,1.6))
    shape('M-5 -48 Q-18 -67 -26 -56 Q-12 -59 -5 -48',hair,navy,1.8)
  }
  // Local +y runs from wrist to fingertips. Curl each finger a little later than its neighbour.
  function hand(gesture,side) {
    const fingers = []
    for (let j=0;j<4;j++) {
      const curl = .5+.5*Math.sin(tau*b-.85*j+side)
      const open = gesture==='wave' ? 1-.5*curl : Number(j===0 || (j===1 && gesture==='peace'))
      const x = j*3.5-5.25, angle = (j-1.5)*.26+(gesture==='peace' && j===1 ? .45 : .08*wave)
      const length = [11,13,11,8][j]*open
      fingers.push([x,7,x+length*Math.sin(angle),8+length*Math.cos(angle)])
    }
    fingers.push([-4,2,-10,gesture==='wave' ? 4 : 8])
    for (const color of [navy,peach]) {
      const outline = color===navy
      ellipse(0,4,outline?9:7,outline?9:7,color)
      c.strokeStyle=color; c.lineWidth=outline?6.8:3.4
      for (const [x,y,u,v] of fingers) {
        c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()
      }
    }
    shape('M-4 7 Q-1 5 1 7',null,'#d39581',1.2)
  }
  function poseHands() {
    for (const s of [-1,1]) at(0,0,0,()=>{
      const x = heart>0 ? 24 : 49+4*wave
      const y = heart>0 ? -40 : -77+5*sway+(second>0 ? -9*s : 0)
      for (const [color,w] of claudia ? [[navy,17],[peach,12]] : [[navy,23],[shirt,18]]) {
        c.strokeStyle=color;c.lineWidth=w;c.beginPath();c.moveTo(21,-52)
        c.quadraticCurveTo(44,-3,46,-22);c.lineTo(x,y);c.stroke()
      }
      if (heart>0) {
        shape('M28 -49 L20 -47 Q12 -66 0 -51 Q-2 -47 3 -46 Q10 -53 13 -44 L3 -36 Q-2 -33 1 -30 Q5 -27 17 -35 L27 -34Z',peach,navy,2)
        shape('M14 -44 Q24 -42 17 -38 M15 -40 L19 -38',null,'#cd8a7c',1.5)
        shape('M23 -49 L31 -50 33 -30 26 -32Z',cream)
      } else {
        at(x,y,Math.PI+.3*s*step+.22*wave,()=>{
          hand(first>0 ? (s<0?'peace':'wave') : 'point',s)
          shape('M-10 -10 H10 V0 H-10Z',cream,navy,1.6)
        })
      }
    },s)
    if (heart>0) {
      const pulse = 1-.16*beat
      at(0,-44,0,()=>shape('M0 8 Q-13 0 -8 -6 Q-4 -10 0 -5 Q4 -10 8 -6 Q13 0 0 8','#ff436d',cream,1.4),pulse,pulse)
    }
  }
  function sleeve(side) {
    // Angles are measured outwards from the downward vertical, then mirrored.
    const a = side*sway, k = side*step
    const poses = [[.97+.6*a, 2.36+.54*a], [1.35+.7*k,1.36+1.13*k],
      [2.41+.23*a,2.96+.26*wave], [1.43+.17*beat,1.56+.26*wave],
      [.83+.78*a,1.08+1.2*a], [1.88+.33*step,2.45+.35*beat],
      [1.35+side*turn,1.5+side*turn*1.54],[.64+.38*k,2.93+.32*wave]]
    const [u,l]=poses[move]
    const upper = (1-spin)*u+spin*1.57, lower = (1-spin)*l+spin*1.52
    const reach = side*forward + lateral*(.38+.42*step) * (1-spin)
    at(23*side*forward,-56,0,()=>{
      at(0,0,-upper,()=>{
        if (claudia) {
          shape('M-7 -2 H7 V34 H-7Z',peach)
          fabric('M-11 -1 Q-2 -18 11 -7 Q18 6 10 15 L-10 15 Q-16 9 -11 -1Z')
          shape('M-10 12 H10 V17 H-10Z',cream,navy,1.6)
          return
        }
        fabric('M-11 0 Q-7 -17 9 -9 L14 30 -12 35Z')
        shape('M-10 2 L-1 26 -9 31Z',pleat,null)
      })
      at(31*Math.sin(upper),31*Math.cos(upper),-lower,()=>{
        const gesture = move===2 ? 'peace' : move%2 ? 'point' : 'wave'
        at(0,34,.52*wave+.18*k,()=>hand(gesture,side),.93,.93)
        if (claudia) {
          shape('M-7 1 Q0 -12 7 1 L6 34 -6 34Z',peach)
          shape('M-7 25 L7 24 7 31 -7 32Z',satin,navy,1.7)
          ellipse(2,28,2,2,gold)
          return
        }
        fabric('M-12 2 Q1 -17 13 -5 L15 27 10 36 -11 36 -14 25Z')
        shape('M-13 3 L-1 28 -12 28Z',pleat,null)
        shape('M-13 26 L14 26 11 37 -12 37Z',cream)
        ellipse(6,31,2,2,navy)
      })
    },Math.sign(reach || side)*Math.max(.5,Math.abs(reach)))
  }
  function dress() {
    // The waist follows the hips. The lower folds lag and spread on turns.
    const lag = Math.sin(Math.PI*b-1.2), flare = .9*spin+.15*Math.abs(step)
    const drift = 15*lag + 24*(yaw-oldYaw) - 7*travel
    const hem = (i) => {
      const u = i/8, x = 2*u-1, phase = tau*b-6*u
      return [x*(55+flare*30)+drift, 69-9*x*x-9*flare+5*Math.sin(phase)+x*(10*lag-9*spin)-.24*jump]
    }
    c.beginPath(); c.moveTo(-18,-11); c.lineTo(18,-11)
    const [right,ry]=hem(8)
    c.bezierCurveTo(32,11,25+drift*.55,ry-12,right,ry)
    for (let i=7; i>=0; i--) {
      const [x,y]=hem(i), [px,py]=hem(i+1)
      c.quadraticCurveTo((x+px)/2,(y+py)/2+(i%2?5:-2),x,y)
    }
    c.bezierCurveTo(-25+drift*.55,hem(0)[1]-12,-32,11,-18,-11); c.closePath()
    c.fillStyle=satin; c.fill(); c.lineWidth=3; c.strokeStyle=navy; c.stroke()
    c.save(); c.clip()
    for (let i=0; i<8; i++) {
      const [x,y]=hem(i), [nx,ny]=hem(i+1), waist=(i-4)*4
      c.beginPath(); c.moveTo(waist,-9)
      c.quadraticCurveTo(waist*1.6+drift*.28,28,x,y+4); c.lineTo(nx,ny+4)
      c.quadraticCurveTo(waist*1.6+drift*.35+9,21,waist,-9)
      c.fillStyle=i%2 ? light : '#1651d9'; c.fill()
    }
    c.beginPath()
    for (let i=0;i<=8;i++) { const [x,y]=hem(i); c.lineTo(x,y-5) }
    c.strokeStyle=trim; c.lineWidth=2; c.stroke(); c.restore()
  }
  ellipse(center,658,67+beat*6,6,'#241c3926')
  if (spin>.48 && !(claudia && count>52 && count<55.2)) {
    for (const s of [-1,1]) at(center,534,0,()=>{
      shape('M-61 56 Q-136 42 -80 21 M-62 64 Q-113 57 -119 42',null,'#54437a99',2.5)
    },s)
  }
  for (const side of [-1,1]) {
    const size = .8+.38*side*wave
    at(center+side*((claudia ? 88 : 105)+7*step),465+side*45+10*beat,step*.2,()=>shape(sparkle,'#ffc02c',navy,1.6),size,size)
    at(center+side*85,590+side*17+12*wave,.2*sway,()=>shape(sparkle,mint,navy,1.5),size*.62,size*.62)
  }
  at(center+dx,513+bounce,0,()=>{
    leg(-facing);leg(facing)
    at(0,0,lean,()=>{
      if (claudia) at(0,-2,hip*.5-.19*step+.12*(yaw-oldYaw)-lean*.5,dress,.75+.25*width,1)
      else at(0,-10,-.22*step+.08*wave+.2*(yaw-oldYaw)+hip-lean*.5,()=>{
        shape('M-21 -4 Q-32 21 -61 70 Q-21 90 0 84 Q37 88 61 69 Q34 26 21 -4Z',black)
        shape('M-15 0 L-48 74 -27 78 -9 16 -12 82 5 82 4 19 18 82 35 78 13 10 45 72 54 69 20 1Z',pleat,null)
        shape('M-55 66 Q0 89 55 65',null,shade,2)
      },width+.97*spin,1-.24*spin)
      if (close<.36) {
        sleeve(-facing)
        if (profile<.76) sleeve(facing)
      }
      at(0,0,0,()=>{
        if (claudia) {
          fabric('M-11 -69 L-28 -60 -21 -36 21 -36 28 -60 11 -69Z')
          shape('M-8 -79 L-8 -65 Q0 -58 8 -65 L8 -79Z',peach)
          shape('M-25 -60 L-19 -65 -14 -44 14 -44 19 -65 25 -60 20 -37 -20 -37Z',satin,navy,2)
          if (forward<0) {
            shape('M-23 -49 H23 L17 -13 19 -6 Q0 -2 -19 -6 L-17 -13Z',satin)
            shape('M0 -48 V-12',null,seam,2)
            shape('M-17 -15 Q0 -11 17 -15 L18 -9 Q0 -5 -18 -9Z',bob,navy,1.4)
            return
          }
          shape('M-23 -54 Q0 -48 23 -54 L19 -13 20 -6 Q0 -2 -20 -6 L-19 -13Z',satin)
          shape('M-19 -49 L-10 -48 -12 -15 -16 -15Z',light,null)
          shape('M-10 -68 L-22 -61 Q-17 -40 0 -53 Q17 -40 22 -61 L10 -68 Q0 -59 -10 -68Z',cream)
          at(lateral*13,-51,.15*step-.08*wave,bow,.74,.78)
          for (const y of [-36,-25]) ellipse(lateral*12,y,2.4,2.4,cream,navy,1.3)
          shape('M-17 -15 Q0 -11 17 -15 L18 -9 Q0 -5 -18 -9Z',bob,navy,1.4)
          if (forward>0) ellipse(lateral*12,-11,4,3,gold)
          return
        }
        fabric('M-11 -72 L-28 -63 -21 -29 -25 -10 Q0 -3 25 -10 L21 -29 28 -63 11 -72Z')
        shape('M-23 -55 L-15 -34 -18 -13 -22 -12 -19 -28Z',pleat,null)
        shape('M-25 -62 Q-24 -46 -10 -40 L0 -49 10 -40 Q24 -46 25 -62 L12 -71 -12 -71Z',cream)
        shape('M-23 -18 Q0 -12 23 -18 L23 -12 Q0 -6 -23 -12Z',pleat)
        if (forward>0) at(lateral*16,-45,.09*step,bow,1-.4*profile)
      },width,1)
      if (profile>=.76 && close<.36) sleeve(facing)
      if (claudia) at(0,-104+3*beat,-lean*.55+.16*Math.cos(Math.PI*b-.4),face,.94,.89)
      else at(0,-102+2*beat,-lean*.5+.13*sway,face,.93,.87)
      if (close>=.36) poseHands()
    })
  },1.02,1.08)
}
