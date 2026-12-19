import { dance } from './dancer.js'
import { seconds } from './sound.js'

const ink = '#151b24', grey = '#505861', paper = '#fffdf2', red = '#ac0924'
const icons = {
  person: 'M9 4A3 3 0 1 0 15 4A3 3 0 1 0 9 4 M6 16V10Q6 8 9 8H15Q18 8 18 10V16H16V23H13V16H11V23H8V16Z',
  capital: 'M4 4H20V20H4Z',
  cash: 'M2 5H22V19H2Z M8 12A4 4 0 1 0 16 12A4 4 0 1 0 8 12 M5 12H5.1 M19 12H19.1',
  cap: 'M1 8L12 3L23 8L12 13Z M5 11V17Q12 22 19 17V11 M22 9V16',
  work: 'M2 8H22V20H2Z M8 8V4H16V8 M2 12Q12 17 22 12 M12 13V16',
  chip: 'M5 5H19V19H5Z M9 9H15V15H9Z M9 2V5 M15 2V5 M9 19V22 M15 19V22 M2 9H5 M2 15H5 M19 9H22 M19 15H22',
  bank: 'M2 8L12 2L22 8Z M5 11V18 M12 11V18 M19 11V18 M2 21H22',
  desk: 'M3 4H21V17H3Z M12 17V21 M8 21H16',
}
for(const key in icons)icons[key]=new Path2D(icons[key])
const months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ')
const clamp = x => Math.max(0, Math.min(1, x))
const amount = x => x.toFixed(x >= 100 ? 0 : 1)
const multiple = x => x.toFixed(x >= 5 ? 1 : 2) + '×'
const cues = {
  A: [
    [0, 'Can AI wealth prevent unrest?'],
    [1.5, 'Pressure for unrest rises at home and abroad.'],
    [3.5, 'Could falling relative pay spur graduate protests?'],
    [5.5, 'US pressure nears its peak.'],
    [7, 'Dividends begin. US pressure falls.'],
    [8, 'With aid alone, pressure abroad keeps rising.'],
    [9, 'US unrest pressure falls. So does workers’ share.'],
  ],
  D: [
    [0, 'Can AI wealth prevent unrest?'],
    [1.5, 'The economy grows. So does political stress.'],
    [3.5, 'Could falling relative pay spur graduate protests?'],
    [5, 'Desk pay collapses. US pressure surges.'],
    [6, 'US pressure reaches 3.79× its 2025 level.'],
  ],
}

export function dashboard(c, data, econ, site) {
  const series = (model, id) => data[model].find(s => s.id === id)
  const outside = series('turchin', 'non_us_services')
  const pressureColor = v => v.toFixed(2)==='1.00' ? ink : v>1 ? red : '#007353'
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
  function heading(icon,label,x,y,width=185) {
    rect(x,y-17,21,21,ink)
    c.save();c.translate(x+2,y-15);c.scale(.71,.71)
    c.strokeStyle=paper;c.lineWidth=2.1;c.stroke(icons[icon]);c.restore()
    text(label,x+27,y,17,ink,'left',false,width-27)
  }
  function meter(x,y,fraction,color,width=185,n=20) {
    const step=(width+2)/n
    for(let i=0;i<n;i++){
      rect(x+i*step,y,step-2,10,'#d5d4cb')
      rect(x+i*step,y,(step-2)*clamp(n*fraction-i),10,color)
    }
  }
  function participationIcons(pct,color) {
    // One row of twenty people: one figure per five percentage points.
    const person=new Path2D('M1.5 2A2 2 0 1 1 5.5 2A2 2 0 1 1 1.5 2 M0 6Q0 4.5 1.5 4.5H5.5Q7 4.5 7 6V10H5.7V16H4V11H3V16H1.3V10H0Z')
    for(let i=0;i<20;i++){
      c.save();c.translate(525+9*i,262)
      c.fillStyle='#d5d4cb';c.fill(person)
      c.beginPath();c.rect(0,0,7*clamp(pct/5-i),16);c.clip()
      c.fillStyle=color;c.fill(person);c.restore()
    }
  }
  function symbol(key,x,y,size,color) {
    c.save();c.translate(x,y);c.scale(size/24,size/24)
    if(key==='chip'){
      c.strokeStyle=color;c.lineWidth=2.7;c.stroke(icons.chip)
    }else{
      c.fillStyle=color;c.fill(icons[key])
    }
    c.restore()
  }
  function outputMix(left,workers,capital) {
    const groups=[['person','Pay',ink],['chip','AI','#255e95'],['capital','Capital','#909186']]
    // Round cumulative boundaries, so the three shares always occupy twenty places.
    for(let i=0;i<20;i++){
      const group=i<Math.round(workers/5)?0:i<20-Math.round(capital/5)?1:2
      const [key,,color]=groups[group]
      symbol(key,left+i%10*18.5,448+Math.floor(i/10)*17,16,color)
    }
    for(const [i,[key,name,color]] of groups.entries()){
      const x=left+[0,58,104][i]
      symbol(key,x,482,16,color);text(name,x+18,495,14,grey)
    }
  }
  function graph(s, offset, dashed=false) {
    const n = Math.min(offset, s.years.length-1)
    const points = s.central.slice(0, Math.ceil(n)+1).map((v,i) => [52+44*i, 256-23*v])
    const [x,y] = points[points.length-1] = [52+44*n, 256-23*sample(s.central,n)]
    for(const [top,h,color] of [[110,123,red],[233,30,'#007353']]){
      c.save();c.beginPath();c.rect(45,top,455,h);c.clip()
      line(points,color,4,dashed);c.restore()
    }
    c.beginPath(); c.arc(x,y,6,0,2*Math.PI); c.fillStyle=pressureColor(sample(s.central,n));c.fill()
    return [x,y]
  }
  function sample(values, t) {
    const i = Math.floor(t)
    return values[i] + (t-i) * (values[Math.ceil(t)] - values[i])
  }
  // Cue Hermes just before the steepest annual fall, and linger on the low value.
  function drop(values,race,throughEnd=false) {
    let end=1
    for(let i=2;i<values.length;i++){
      if(values[i-1]-values[i]>values[end-1]-values[end])end=i
    }
    const yearTime=i=>seconds*(.025+.835*(race ? i*.86/7 : i/10))
    return [yearTime(end-1)-.38,yearTime(throughEnd?values.length-1:end)+.55]
  }
  const reactions={}
  for(const cut of ['A','D']){
    const race=cut==='D'
    const id=race?'us_race':'us_plan_a'
    const desk=series('campante_chor',id).loss_pct.map(v=>100-v)
    const labour=series('rentier',id).nonhuman_pct.map(v=>100-v)
    const pay=drop(desk,race), wages=drop(labour,race,true)
    if(race)pay[1]-=.45
    wages[0]=Math.max(wages[0],pay[1]-.1)
    reactions[cut]={pay,wages}
  }
  function react(image,[start,end],time,x,y,side) {
    if(time<=start || time>=end)return
    const t=(time-start)/(end-start)
    const up = Math.min(1,(time-start)/.22,(end-time)/.22)
    const size=.76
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
    const s = series('turchin',id)
    const wages = series('rentier',id).nonhuman_pct
    // Both edits hold the final frame; Race lingers on 2031 before the break.
    const elapsed = clamp((progress - .025) / .835)
    const year = race ? (elapsed < .86 ? 7*elapsed/.86 : 7+3*(elapsed-.86)/.14) : 10*elapsed
    const broken = race && year >= 7
    const offset = Math.min(year, wages.length-1)
    const t = Math.min(offset, s.years.length-1)
    const pct = 100 - sample(wages,offset)
    const rows=Object.values(econ[cut])
    const metric = key => sample(rows.map(row => row[key]),offset)
    const psi = sample(s.central,t), loss = sample(series('campante_chor',id).loss_pct,t)
    const watch = dancer==='vrm' || dancer==='claudia'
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
    const wageColor = pct < 50 ? red : ink
    c.lineCap = 'round'; c.lineJoin = 'round'
    rect(0,0,730,720,broken ? '#ffe0db' : paper)
    rect(0,0,730,76,accent)
    text('INSTABILITY',20,57,53,paper,'left',false,343)
    text('AI 2040',382,33,20,paper)
    text(race ? 'Plan D · Race' : 'Plan A · Dividend',382,56,16,paper,'left',false,151)
    rect(550,17,158,42,paper)
    text(broken ? 'DEC 2032' : date,629,47,25,accent,'center',true)
    text('Pressure for unrest',25,106,23,accent)
    text('Turchin PSI  /  2025 = 1×',492,105,16,grey,'right',false,224)
    for (const v of [0,1,3,6]) {
      const y = 256-v*23
      text(v+'×',42,y+5,14,grey,'right',true)
      line([[52,y],[492,y]],v===1 ? '#858980' : '#d2d2c7',1,v===1)
    }
    for (let i=0;i<=10;i+=2) text(2025+i,52+i*44,278,14,grey,'center',true)
    line([[52+44*offset,116],[52+44*offset,256]],'#aaa99e',1,true)
    if (!race) graph(outside,year,true)
    const usPoint = graph(s,t)
    function readPSI(y, name, value, dashed) {
      const color=pressureColor(value)
      line([[527,y-6],[550,y-6]],color,4,dashed)
      text(name,560,y,16,ink,'left',false,147)
      text(multiple(value),525,y+42,42,color)
    }
    if (race) {
      readPSI(126,year>6 ? 'US · 2031' : 'United States',psi,false)
      const participation=metric('participation')
      heading('work','US participation',525,211,180)
      text(participation.toFixed(1)+'%',525,250,37,accent)
      participationIcons(participation,accent)
    } else {
      readPSI(117,'RoW · aid only',sample(outside.central,year),true)
      readPSI(215,'United States',psi,false)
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
      text('Outside model range: relative wage < 0.05',100,330,24,paper,'left',false,608)
    } else {
      const cueTime = !race && year>6 && year<7 ? 7 : year
      const [,caption] = cues[cut].findLast(([i]) => cueTime>=i)
      text(caption,365,330,26,paper,'center',false,688)
    }
    // Move meters out of the dancer's path without stretching their scales.
    const left=25-19*clamp((-shift-35)/60)
    const right=535+19*clamp((shift-35)/42)
    const gdp=metric('trillion'), growth=gdp/econ[cut][2025].trillion
    text('US GDP',left,374,17,ink)
    text('$'+amount(gdp)+'T',left+185,374,23,ink,'right',false,107)
    text(growth.toFixed(1)+'× vs 2025',left,397,16,grey)
    // Annual bars grow on a fixed linear scale within each cut, including the current year.
    const pitch=187/rows.length
    for(let j=0;j<=Math.ceil(offset);j++){
      const value=j>offset?gdp:rows[j].trillion
      const height=59*value/rows.at(-1).trillion
      rect(left+j*pitch,440-height,pitch-2,height,ink)
    }
    rect(left,441,185,1,'#a9ada7')
    outputMix(left,pct,metric('capital'))
    if (!race) {
      heading('cash','Dividend / adult / yr',left,521)
      for(const [i,label,key,color] of [[0,'US','dividend',ink],[1,'RoW','row_dividend',grey]]){
        const cash=metric(key), y=546+i*22
        const value=cash>=1000 ? '$'+Math.round(cash/1000)+'k' : '$'+Math.round(cash)
        text(label,left,y,15,color)
        meter(left+43,y-11,cash/1e6,color,81,10)
        text(value,left+185,y,17,color,'right',false,58)
      }
    } else {
      const automation=metric('automation')
      heading('chip','AI + robots',left,521)
      text(automation.toFixed(1)+'%',left,552,29,ink)
      text('of GDP',left+185,552,15,grey,'right')
      meter(left,560,automation/100,ink)
    }
    heading('cap','Graduate backlash',left,600)
    const payColor=loss>10 ? red : ink
    text('Relative pay loss',left,622,15,grey,'left',false,129)
    text(Math.round(loss)+'%',left,648,26,payColor)
    if(race && year>6)text('2031',left+81,647,14,grey)
    if(watch)react(hermes,reactions[cut].pay,time,left+157,650,1)
    meter(left,654,loss/100,payColor)

    heading('work','US wages / GDP',right,375,166)
    const shareLabel=pct.toFixed(pct<1?2:1)+'%'
    text(pct<50 ? corrupt(shareLabel,2) : shareLabel,right+166,419,39,wageColor,'right',false,124)
    if(watch)react(hermes,reactions[cut].wages,time,right+22,426,-1)
    for (let i=0;i<100;i++) {
      const x=right+i%20*8.4, y=430+Math.floor(i/20)*10
      rect(x,y,6.4,8,'#d5d4cb');rect(x,y,6.4*clamp(pct-i),8,wageColor)
    }
    text('Labour share today',right,501,16,grey,'left',false,166)
    for (const [i,name,code] of [[0,'Qatar','QAT'],[1,'Venezuela','VEN']]) {
      const v=benchmark(code), color = pct<v ? red : grey
      text(name,right,522+i*21,15,color)
      text(v.toFixed(1)+'%',right+166,522+i*21,15,color,'right',true)
    }
    const share=race ? metric('cognitive') : year>=9 ? 100 : year>=7 ? 80 : 0
    const label=race ? (share<.01 ? '<0.01%' : share.toFixed(1)+'%') : (share?'≈':'')+share+'%'
    const alert=race ? share<20 : share>50
    heading(race?'desk':'bank',race?'Desk wages':'AI permit fees',right,578,166)
    text(alert?corrupt(label,3):label,right+166,616,39,alert?red:ink,'right',false,166)
    meter(right,624,share/100,alert?red:ink,166)
    text(race?'of US GDP':'of US federal revenue',right+166,654,15,grey,'right',false,166)
    rect(0,670,730,50,accent)
    if (dancer === 'chika' || dancer === 'vrm') overlay()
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
