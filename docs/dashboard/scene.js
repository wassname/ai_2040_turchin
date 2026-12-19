import { dance } from './dancer.js'

const ink = '#151b24', grey = '#505861', paper = '#fffdf2', red = '#ac0924', green = '#007353'
const months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ')
const clamp = x => Math.max(0, Math.min(1, x))
const amount = x => x.toFixed(x >= 100 ? 0 : 1)
const multiple = x => x.toFixed(x >= 5 ? 1 : 2) + '×'
const cues = {
  A: [
    [0, 'Who needs whom?'], [1, 'The economy grows. Labour’s share shrinks.'],
    [3, 'The pay gap between desk and manual work narrows.'],
    [5, 'Political stress rises at home and abroad.'],
    [6, 'Human wages fall below half of US output.'],
    [7, 'The first Citizen’s Dividend lands. US stress falls.'],
    [8, 'US workers now earn less of GDP than in the UAE today.'],
    [9, 'US workers now get less of GDP than workers in Qatar.'],
    [10, 'US workers get a smaller share than in Venezuela today.'],
  ],
  D: [
    [0, 'Who needs whom?'], [1, 'The economy grows. Labour’s share shrinks.'],
    [3, 'The pay gap between desk and manual work narrows.'],
    [5, 'Cognitive work now pays less than physical work.'],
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
  return (cut, progress, beat, dancer, overlay, hermes) => {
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
    const warning = broken && beat%2 < .7 ? '#ce112e' : red
    const accent = broken ? warning : ink
    const prosperity = broken ? red : green
    const wageColor = pct < 50 ? red : ink
    c.lineCap = 'round'; c.lineJoin = 'round'
    rect(0,0,730,720,broken ? '#ffe0db' : paper)
    rect(0,0,730,7,broken ? warning : green)
    line([[25,42],[35,42],[44,25],[52,56],[61,35],[66,42],[77,42]],accent,4)
    text('Instability 2040',89,54,35,accent,'left',false,268)
    text(race ? 'Plan D · Race' : 'Plan A · Dividend',520,50,19,accent,'right',false,151)
    rect(540,20,165,44,accent); text(broken ? 'DEC 2032' : date,622,51,26,paper,'center',true)
    rect(25,77,680,2,accent)
    text('POLITICAL STRESS',25,105,19,accent,'left',true)
    text('Turchin PSI  /  2025 = 1×',492,105,16,grey,'right')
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
      text(multiple(value),525,y+42,42,color)
    }
    if (race) {
      readPSI(137,year>6 ? 'US · 2031' : 'United States',psi,red,false)
      text('US work participation',525,218,16,grey,'left',false,180)
      text(metric('participation').toFixed(1)+'%',525,257,37,accent)
    } else {
      readPSI(117,'Non-US services',sample(outside.central,year),red,true)
      readPSI(215,'United States',psi,green,false)
    }
    rect(0,296,730,51,broken ? warning : ink)
    if (broken) {
      text('MODEL DOMAIN BROKEN',26,331,27,paper,'left',true)
      text('2032  /  w < 0.05',704,329,21,paper,'right',true)
    } else {
      const [at,caption] = cues[cut].findLast(([i]) => year>=i)
      text(2025+at,25,329,21,'#92f7c4','left',true)
      text(caption,100,329,21,paper,'left',false,608)
    }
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
    reading('Cognitive / physical pay',(Math.round(lossNow)>0?'−':'')+Math.round(lossNow)+'%',25,581,lossNow>10 ? red : ink,payNote)
    text('Worker bargaining power',705,371,17,ink,'right',false,210)
    text('Proxy: US earned wages / GDP',705,389,15,grey,'right',false,210)
    text(pct.toFixed(pct<1?2:1)+'%',705,426,41,wageColor,'right')
    for (let i=0;i<100;i++) {
      const x = 498+i%20*10.5, y = 435+Math.floor(i/20)*10
      rect(x,y,8,8,'#d5d4cb'); rect(x,y,8*clamp(pct-i),8,wageColor)
    }
    text('Workers’ share today',498,501,16,grey)
    for (const [i,name,code] of [[0,'Qatar','QAT'],[1,'Venezuela','VEN']]) {
      const v=benchmark(code), color = pct<v ? red : grey
      text(name,498,521+i*21,15,color)
      text(v.toFixed(1)+'%',705,521+i*21,15,color,'right',true)
    }
    rect(498,551,207,1,'#b4b6ad')
    if (race) {
      text('Cognitive wages',705,581,17,grey,'right')
      const share = metric('cognitive')
      text(share<.01 ? '<0.01%' : share.toFixed(1)+'%',705,622,42,share<20?red:ink,'right')
      text('of US GDP',705,644,15,grey,'right')
    } else {
      const permits = year>=9 ? '≈100%' : year>=7 ? '≈80%' : '0%'
      text('AI permit fees',705,581,17,grey,'right')
      text(permits,705,622,42,year>=7?red:ink,'right')
      text('of US federal revenue',705,644,15,grey,'right')
    }
    rect(0,670,730,50,accent)
    if (dancer === 'chika') overlay()
    else if (dancer !== 'none') dance(c,beat,progress,usPoint,broken,dancer === 'claudia' ? hermes : null)
    const end = broken ? `${date} / NO NEW DATA` : 'AI 2040 / US CENTRAL'
    // Keep lettering in front of the dancers as they step onto the bar.
    c.strokeStyle=accent; c.lineWidth=5
    c.font='bold 20px monospace'; c.textAlign='left'; c.strokeText(site,25,705,421)
    text(site,25,705,20,paper,'left',true,421)
    c.font='bold 16px monospace'; c.textAlign='right'; c.strokeText(end,705,704)
    text(end,705,704,16,paper,'right',true)
  }
}
