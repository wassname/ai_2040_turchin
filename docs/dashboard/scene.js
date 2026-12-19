import { dance } from './dancer.js'
import { seconds } from './sound.js'

const ink = '#151b24', grey = '#505861', paper = '#fffdf2', red = '#ac0924', green = '#007353'
const months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ')
const clamp = x => Math.max(0, Math.min(1, x))
const amount = x => x.toFixed(x >= 100 ? 0 : 1)
const multiple = x => x.toFixed(x >= 5 ? 1 : 2) + '×'
const cues = {
  A: [
    [0, 'Can citizens lose power even as the streets get calmer?'],
    [1, 'Workers pay taxes. What if AI pays the bills instead?'],
    [3, 'The pay gap between desk and manual work narrows.'],
    [5, 'What if the career you trained for disappears?'],
    [6, 'Less than half of US output now goes to workers.'],
    [7, 'Dividends begin. US stress falls if debt falls too.'],
    [8, 'AI permits now supply most US federal revenue.'],
    [9, 'US workers get less of GDP than workers in Qatar today.'],
    [10, 'US stress falls. Workers’ bargaining power may fall too.'],
  ],
  D: [
    [0, 'What happens when the economy no longer needs workers?'],
    [1, 'GDP grows. Less of it goes to workers.'],
    [3, 'The pay gap between desk and manual work narrows.'],
    [5, 'Desk jobs now pay less than manual work.'],
    [6, 'GDP takes off. How much leverage do workers have left?'],
  ],
}

export function dashboard(c, data, econ, site) {
  const series = (model, id) => data[model].find(s => s.id === id)
  const outside = series('turchin', 'non_us_services')
  const benchmark = code => 100 - data.benchmarks.ilo_nonhuman_gdp.find(b => b.code === code).nonhuman_pct
  const line = (points, color, width = 1, dashed = false) => {
    c.beginPath()
    for (const [x,y] of points) c.lineTo(x,y)
    c.strokeStyle = color; c.lineWidth = width
    c.setLineDash(dashed ? [5, 5] : []); c.stroke(); c.setLineDash([])
  }
  const rect = (x,y,w,h,color) => { c.fillStyle = color; c.fillRect(x,y,w,h) }
  function text(str,x,y,size,color=ink,align='left',mono=false,max=730) {
    c.font = `bold ${size}px ${mono ? 'monospace' : 'Arial, sans-serif'}`
    c.fillStyle = color; c.textAlign = align; c.fillText(str,x,y,max)
  }
  function reading(label, value, x, y, color, sub) {
    text(label, x, y, 17, grey, 'left', false, 217)
    c.save(); c.shadowBlur = 9; c.shadowColor = color + '35'
    text(value, x, y+41, 43, color, 'left', false, 217)
    c.restore()
    if (sub) text(sub, x, y+63, 15, grey, 'left', false, 217)
  }
  function graph(s, offset, color, dashed=false) {
    const n = Math.min(offset, s.years.length-1)
    const points = s.central.slice(0, Math.ceil(n)+1).map((v,i) => [52+44*i, 256-23*v])
    const [x,y] = points[points.length-1] = [52+44*n, 256-23*sample(s.central,n)]
    line(points,color,4,dashed)
    c.beginPath(); c.arc(x,y,6,0,2*Math.PI); c.fillStyle = color; c.fill()
    return [x,y]
  }
  function sample(values, t) {
    const i = Math.floor(t)
    return values[i] + (t-i) * (values[Math.ceil(t)] - values[i])
  }
  // Use first crossings, not frame numbers, so reactions follow the scenario data.
  function reactions(race) {
    const id = race ? 'us_race' : 'us_plan_a'
    const events = []
    function at(year,x,y,side=1) {
      const elapsed = race ? year*.86/7 : year/10
      events.push({start:seconds*(.025+.835*elapsed),x,y,side})
    }
    function cross(values,limit,x,y,side,falling=false) {
      const i = values.findIndex(v => falling ? v<limit : v>limit)
      if (i>0) at(i-1+(limit-values[i-1])/(values[i]-values[i-1]),x,y,side)
    }
    const psi = race ? series('turchin',id) : outside
    cross(psi.central,1.5,677,race?188:172)
    cross(psi.central,race?3:4,677,race?188:172)
    const pay = series('campante_chor',id).loss_pct
    for (const v of [10,40]) cross(pay,v,186,655)
    const wages = series('rentier',id).nonhuman_pct
    for (const v of [50,benchmark('QAT'),benchmark('VEN')]) cross(wages,100-v,530,433,-1)
    if (race) {
      const rows = Object.values(econ.D)
      cross(rows.map(r=>r.cognitive),20,523,633,-1,true)
      cross(rows.map(r=>r.participation),50,675,277,1,true)
    } else at(7,523,633,-1)
    // Don't double-print a head when two benchmarks fall in quick succession.
    for(const event of events){
      const next=events.find(e=>e.x===event.x && e.start>event.start)
      event.duration=next ? Math.min(.93,next.start-event.start) : .93
    }
    return events
  }
  const reactionsByCut = {A:reactions(false),D:reactions(true)}
  function react(image,{start,x,y,side,duration},time) {
    const t = (time-start)/duration
    if(t<=0 || t>=1)return
    const up = Math.min(1,Math.sin(Math.PI*t)*1.75)
    const size=y===433 ? .65 : y<347 ? .82 : .92
    c.save();c.translate(x,y);c.scale(side*size,size)
    c.beginPath();c.rect(-39,-72,78,72);c.clip()
    c.translate(0,-55*up);c.rotate(.17*Math.sin(11*t)-.08)
    c.drawImage(image,-26,0,52,57)
    c.scale(side,1)
    if(t>.18 && t<.76)text(t<.42?'?':'!',23*side,17,24,red,'center',true)
    c.restore()
  }
  return (cut, progress, beat, dancer, overlay, hermes, shift=0, animate=true) => {
    const race = cut === 'D', id = race ? 'us_race' : 'us_plan_a'
    const s = series('turchin',id), loss = series('campante_chor',id).loss_pct
    const wages = series('rentier',id).nonhuman_pct
    // Both edits hold the final frame; Race lingers on 2031 before the break.
    const elapsed = clamp((progress - .025) / .835)
    const year = race ? (elapsed < .86 ? 7*elapsed/.86 : 7+3*(elapsed-.86)/.14) : 10*elapsed
    const broken = race && year >= 7
    const offset = Math.min(year, wages.length-1)
    const t = Math.min(offset, s.years.length-1)
    const pct = 100 - sample(wages,offset)
    const metric = key => sample(Object.values(econ[cut]).map(row => row[key]), offset)
    const psi = sample(s.central,t), lossNow = sample(loss,t)
    const peak = Math.max(lossNow,...loss.slice(0,Math.floor(t)+1))
    const month = Math.floor(year*12) + 11
    const date = `${months[month%12]} ${2025+Math.floor(month/12)}`
    const time = seconds*progress
    const shard = Math.floor(time*30) - Math.ceil(seconds*30*(.025+.835*.86))
    const effects = animate && dancer!=='none' && time<seconds-1
    const glitch = effects && broken && (shard<9 || shard%29<4 || shard%43<3)
    // A damaged glyph lasts a few frames; pause on a clean end card.
    function corrupt(value,slot) {
      const frame=Math.floor(time*30)
      const period=broken?23:year>5?51:83
      const phase=(frame+slot*13)%period
      if(year<2 || !effects || phase>2)return value
      const symbols=['✿','✦','♣','☂','✈','☯']
      const glyph=symbols[(Math.floor(frame/period)+slot)%symbols.length]
      return value.replace(/\d(?=\D*$)/,glyph)
    }
    const warning = glitch ? '#ce112e' : red
    const accent = broken ? warning : ink
    const prosperity = broken ? red : green
    const wageColor = pct < 50 ? red : ink
    c.lineCap = 'round'; c.lineJoin = 'round'
    rect(0,0,730,720,broken ? '#ffe0db' : paper)
    rect(0,0,730,7,broken ? warning : green)
    line([[25,42],[35,42],[44,25],[52,56],[61,35],[66,42],[77,42]],accent,4)
    text('AI 2040',89,36,22,accent)
    text('Instability & citizen power',89,61,21,accent,'left',false,267)
    text(race ? 'Plan D · Race' : 'Plan A · Dividend',520,50,19,accent,'right',false,151)
    rect(540,20,165,44,accent); text(broken ? 'DEC 2032' : date,622,51,26,paper,'center',true)
    rect(25,77,680,2,accent)
    text('1. Street unrest',25,105,20,accent)
    text('Pressure: Turchin PSI  /  2025 = 1×',492,105,16,grey,'right',false,285)
    for (const v of [0,1,3,6]) {
      const y = 256-v*23
      text(v+'×',42,y+5,14,grey,'right',true)
      line([[52,y],[492,y]],v===1 ? '#858980' : '#d2d2c7',1,v===1)
    }
    for (let i=0;i<=10;i+=2) text(2025+i,52+i*44,278,14,grey,'center',true)
    line([[52+44*offset,116],[52+44*offset,256]],'#aaa99e',1,true)
    if (!race) graph(outside,year,red,true)
    const usColor = race ? red : green
    const usPoint = graph(s,t,usColor)
    function readPSI(y, name, value, color, dashed) {
      line([[527,y-6],[550,y-6]],color,4,dashed)
      text(name,560,y,16,color,'left',false,147)
      const reading=multiple(value)
      text(color===red && value>1.5 && year<=s.years.length-1 ? corrupt(reading,0) : reading,525,y+42,42,color,'left',false,119)
    }
    if (race) {
      readPSI(137,year>6 ? 'US · 2031' : 'United States',psi,red,false)
      text('US work participation',525,218,16,grey,'left',false,180)
      text(metric('participation').toFixed(1)+'%',525,257,37,accent)
    } else {
      readPSI(117,'Non-US services',sample(outside.central,year),red,true)
      readPSI(215,'United States',psi,green,false)
    }
    if (broken) {
      text('2032',428,144,15,grey,'center',true)
      text('PSI = NaN',428,170,22,red,'center',true)
      if (glitch) {
        const scale = c.canvas.width/730
        for(let j=0;j<4;j++) {
          const y=127+(shard*17+j*37)%126, dx=(j%2?1:-1)*(4+shard%11)
          c.drawImage(c.canvas,48*scale,y*scale,451*scale,4*scale,48+dx,y,451,4)
        }
      }
    }
    rect(0,296,730,51,broken ? warning : ink)
    if (broken) {
      text('2032',25,329,21,paper,'left',true)
      text('OUTSIDE MODEL RANGE  /  Relative wage < 0.05',100,329,20,paper,'left',true,608)
    } else {
      const cueTime = !race && year>6 && year<7 ? 7 : year
      const [,caption] = cues[cut].findLast(([i]) => cueTime>=i)
      text(2025+Math.floor(month/12),25,329,21,'#92f7c4','left',true)
      text(caption,100,329,21,paper,'left',false,608)
    }
    // The columns make room for the walk without moving the chart above them.
    const squeeze = side => {
      const scale=1-(side<0 ? .2 : .26)*clamp((side*shift-30)/47)
      c.save();c.translate((side<0?10:720)*(1-scale),0);c.scale(scale,1)
    }
    squeeze(-1)
    reading('US GDP', '$'+amount(metric('trillion'))+'T',25,383,prosperity)
    rect(25,443,209,1,'#b4b6ad')
    if (!race) {
      const cash = metric('dividend')
      reading('Citizen’s Dividend',cash ? '$'+Math.round(cash/1000)+'k' : '$0',25,471,green,'per US adult / year')
    } else {
      reading('AI + robots',metric('automation').toFixed(1)+'%',25,471,accent,'of US GDP')
    }
    rect(25,551,209,1,'#b4b6ad')
    const payNote = race && year>6 ? '2031 vs 2025' : peak-lossNow>.5 ? `vs 2025  ·  worst −${Math.round(peak)}%` : 'vs 2025'
    text('2. Graduate backlash',25,575,18,ink)
    text('Proxy: desk / manual pay',25,594,15,grey,'left',false,210)
    const pay=(Math.round(lossNow)>0?'−':'')+Math.round(lossNow)+'%'
    text(lossNow>10 ? corrupt(pay,1) : pay,25,633,41,lossNow>10 ? red : ink)
    text(payNote,25,653,15,grey)
    c.restore()
    squeeze(1)
    text('3. Power concentration',705,371,18,ink,'right',false,210)
    text('Worker leverage: US wages / GDP',705,389,15,grey,'right',false,210)
    const shareLabel=pct.toFixed(pct<1?2:1)+'%'
    text(pct<50 ? corrupt(shareLabel,2) : shareLabel,705,426,41,wageColor,'right',false,147)
    for (let i=0;i<100;i++) {
      const x = 498+i%20*10.5, y = 435+Math.floor(i/20)*10
      rect(x,y,8,8,'#d5d4cb'); rect(x,y,8*clamp(pct-i),8,wageColor)
    }
    text('Labour share today',498,501,16,grey)
    for (const [i,name,code] of [[0,'Qatar','QAT'],[1,'Venezuela','VEN']]) {
      const v=benchmark(code), color = pct<v ? red : grey
      text(name,498,521+i*21,15,color)
      text(v.toFixed(1)+'%',705,521+i*21,15,color,'right',true)
    }
    rect(498,551,207,1,'#b4b6ad')
    if (race) {
      text('Cognitive wages',705,581,17,grey,'right')
      const share = metric('cognitive')
      const cog=share<.01 ? '<0.01%' : share.toFixed(1)+'%'
      text(share<20?corrupt(cog,3):cog,705,622,42,share<20?red:ink,'right',false,155)
      text('of US GDP',705,644,15,grey,'right')
    } else {
      const permits = year>=9 ? '≈100%' : year>=7 ? '≈80%' : '0%'
      text('AI permit fees',705,581,17,grey,'right')
      text(year>=7?corrupt(permits,3):permits,705,622,42,year>=7?red:ink,'right',false,155)
      text('of US federal revenue',705,644,15,grey,'right')
    }
    c.restore()
    rect(0,670,730,50,accent)
    if (dancer === 'chika' || dancer === 'vrm') overlay()
    else if (dancer !== 'none') dance(c,beat,progress,usPoint,broken,dancer === 'claudia' ? hermes : null)
    if (dancer === 'vrm' || dancer === 'claudia') {
      for(const event of reactionsByCut[cut]) {
        if (event.y>347) squeeze(-event.side)
        react(hermes,event,time)
        if (event.y>347) c.restore()
      }
    }
    const end = broken ? `${date} / NO NEW DATA` : 'AI 2040 / US CENTRAL'
    // Keep lettering in front of the dancers as they step onto the bar.
    c.strokeStyle=accent; c.lineWidth=5
    c.font='bold 20px monospace'; c.textAlign='left'; c.strokeText(site,25,705,421)
    text(site,25,705,20,paper,'left',true,421)
    c.font='bold 16px monospace'; c.textAlign='right'; c.strokeText(end,705,704)
    text(end,705,704,16,paper,'right',true)
  }
}
