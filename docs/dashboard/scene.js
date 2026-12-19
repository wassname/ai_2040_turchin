import { dance } from './dancer.js'
import { seconds } from './sound.js'

const ink = '#151b24', grey = '#505861', paper = '#fffdf2', red = '#ac0924', transfer = '#78389b'
const icons = {
  person: 'M6.5 6.5a5.5 5.5 0 1 0 11 0a5.5 5.5 0 1 0 -11 0 M1 23Q1 14 12 14Q23 14 23 23Z',
  capital: 'M2 22V10H9V2H22V22Z M12 5H19V9H12Z M12 12H19V16H12Z',
  work: 'M2 8H22V20H2Z M8 8V4H16V8 M2 12Q12 17 22 12 M12 13V16',
  robot: 'M10 1H14V6H23V21H1V6H10Z M5 11H10V16H5Z M14 11H19V16H14Z',
  coin: 'M1 12a11 11 0 1 0 22 0a11 11 0 1 0 -22 0Z M5 12a7 7 0 1 0 14 0a7 7 0 1 0 -14 0Z M10.5 6H13.5V18H10.5Z',
}
for(const key in icons)icons[key]=new Path2D(icons[key])
const months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split(' ')
const clamp = x => Math.max(0, Math.min(1, x))
const amount = x => x >= 1000 ? Math.round(x).toLocaleString('en-US') : x.toFixed(x >= 100 ? 0 : 1)
const multiple = x => x.toFixed(x >= 5 ? 1 : 2) + '×'
// News chyrons keyed by years after 2025: AI 2040 chapter events (BREAKING) and Explorer statistics (data releases).
const cues = {
  A: [
    [1, 'TECH', 'AI agents upend software jobs'],
    [2, 'BREAKING', 'Congress passes AI Transparency Act'],
    [3, 'POLITICS', 'AI tops the ballot in the 2028 election'],
    [4, 'BREAKING', 'US and China sign slowdown agreement'],
    [5, 'BREAKING', 'Plan A is established'],
    [7, 'BREAKING', 'First Citizen’s Dividend: $44,600 per adult'],
    [7.5, 'WORLD', 'US starts sending AI aid abroad'],
    [9, 'JOBS', 'Fewer than half of US adults now work'],
    [10, 'BREAKING', 'AI paused at top-expert level'],
    [10.5, 'ECONOMY', 'State checks now 90% of typical income'],
    [11, 'ECONOMY', 'State now pays out 90% of US GDP'],
    [12, 'JOBS', 'One in five US adults still works'],
    [13.2, 'ECONOMY', 'US workers’ share of GDP now below Venezuela’s'],
    [13, 'SCIENCE', 'AI alignment is now a science'],
    [14.5, 'JOBS', 'One in eight US adults still works'],
    [15, 'BREAKING', 'Pause ends: torch passes to AIs'],
  ],
  R: [
    [1, 'TECH', 'AI agents upend software jobs'],
    [3, 'WORLD', 'Allies fear AI power concentrating in the US'],
    [4, 'BREAKING', 'US and China sign slowdown agreement'],
    [7, 'WORLD', 'Smaller nations win bigger shares of robots and chips'],
    [7.5, 'BREAKING', 'First US aid payments reach adults abroad'],
    [10, 'JOBS', 'Fewer than half of adults abroad now work'],
    [11, 'ECONOMY', 'US and Chinese aid passes $40,000 per adult'],
    [12, 'ECONOMY', 'Wages fall to 4% of GDP outside the US and China'],
    [14.6, 'ECONOMY', 'Aid passes $500,000 per adult'],
    [15, 'BREAKING', 'Pause ends: torch passes to AIs'],
  ],
  D: [
    [1, 'TECH', 'AI agents upend software jobs'],
    [3, 'POLITICS', 'AI tops the ballot in the 2028 election'],
    [4, 'BREAKING', 'No deal: US and China race to superintelligence'],
    [5, 'BREAKING', 'AI research is now fully automated'],
    [6, 'BREAKING', 'Superintelligence arrives; US GDP quadruples'],
  ],
}

export function dashboard(c, data, econ, site) {
  const series = (model, id) => data[model].find(s => s.id === id)
  const outside = series('turchin', 'non_us_services')
  const rowCases = [
    ['Aid only',outside.central,red,true],
    ['Resource exporter',series('turchin','non_us_resources').central,'#91520b',false],
    ['Full dividend',Object.values(econ.A).map(r=>r.row_full_psi),'#006f68',false],
  ]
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
  function incomeMix(left,abroad,metric) {
    const cash=v=>v<1000?'$'+Math.round(v):v<1e6?'$'+(v/1000).toFixed(v<20000?1:0)+'k':'$'+(v/1e6).toFixed(1)+'M'
    text('Per adult',left,601,15,grey,'left',false,54)
    text('Earned',left+109,601,15,ink,'right',false,48)
    text('From state',left+185,601,16,transfer,'right',false,72)
    const cases=abroad ? [['Full','row_typical_pay','row_dividend'],['Aid only','row_typical_pay','row_aid']]
                       : [['US','typical_pay','dividend'],['Non-US aid','row_typical_pay','row_aid']]
    for(const [i,[name,payKey,cashKey]] of cases.entries()){
      const y=623+i*29, pay=metric(payKey), payout=metric(cashKey)
      text(name,left,y,15,grey,'left',false,52)
      text(cash(pay),left+109,y,17,ink,'right',false,49)
      text(cash(payout),left+185,y,17,transfer,'right')
      // The denominator here is pay plus transfers, never GDP.
      const earned=pay+payout>0 ? 185*pay/(pay+payout) : 0
      rect(left,y+4,earned,8,ink)
      rect(left+earned,y+4,185-earned,8,transfer)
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
    c.fillStyle=color;c.fill(icons[key],'evenodd')
    c.restore()
  }
  function outputShares(left,cut,metric,growth) {
    // 100 fixed squares, one per percent of GDP, filled column by column so each group stays in place.
    const race=cut==='D', gdp=metric('trillion')
    const wages=metric('wages'), handouts=race?0:metric('handouts'), owned=metric('automation')+metric('capital')
    // Dividends are paid out of AI and capital income, so those owners keep only the remainder.
    const kept=(gdp-wages-handouts)/owned
    const groups=[
      ['person','Workers',ink,wages],
      ...race?[]:[['coin','The state',transfer,handouts]],
      ['robot','AI owners','#155caa',metric('automation')*kept],
      ['capital','Other owners','#62695f',metric('capital')*kept],
    ]
    // Who decides where each dollar goes: workers, the state (handouts) or owners (selectorate view).
    text('Who controls '+(cut==='R'?'non-US':'US')+' GDP',left,375,19,ink,'left',false,185)
    text('$'+amount(gdp)+'T · '+growth.toFixed(growth<100?1:0)+'× 2025',left,396,16,grey,'left',false,120)
    text('■ = 1%',left+185,396,16,grey,'right',false,70)
    // Largest-remainder rounding keeps exactly 100 squares.
    const raw=groups.map(g=>100*g[3]/gdp), counts=raw.map(Math.floor)
    raw.map((v,i)=>[v-counts[i],i]).sort((a,b)=>b[0]-a[0]).slice(0,100-counts.reduce((a,b)=>a+b,0)).forEach(([,i])=>counts[i]++)
    let k=0
    for(const [j,[key,name,color,value]] of groups.entries()){
      for(let n=0;n<counts[j];n++,k++)rect(left+Math.floor(k/5)*9.3,408+k%5*13,7.8,11,color)
      const y=race?492+24*j:486+21*j
      symbol(key,left,y-15,17,color)
      text(name,left+23,y,16,color,'left',false,90)
      text('$'+amount(value)+'T',left+185,y,17,color,'right',false,66)
    }
    // Aid is paid from US and Chinese output, so it is not a share of RoW GDP.
    if(cut==='R')text('+ $'+amount(metric('aid_total'))+'T aid from US + China',left,584,14,transfer,'left',false,185)
    // Wages per adult hide how few adults still earn them.
    if(!race)text(metric('participation').toFixed(1)+'% of adults have a job',left,566,15,grey,'left',false,185)
  }
  function graph(values, n, span, dashed=false, fixedColor=null) {
    const X = i => 52+440*i/span
    const points = values.slice(0, Math.ceil(n)+1).map((v,i) => [X(i), 256-23*v])
    const current=sample(values,n)
    const [x,y] = points[points.length-1] = [X(n), 256-23*current]
    // Lines above 6x leave the chart; the readout still shows the value.
    for(const [top,h,color] of fixedColor?[[110,153,fixedColor]]:[[110,123,red],[233,30,'#007353']]){
      c.save();c.beginPath();c.rect(45,top,455,h);c.clip()
      line(points,color,4,dashed);c.restore()
    }
    const off=y<116
    c.beginPath()
    if(off){c.moveTo(x-7,124);c.lineTo(x+7,124);c.lineTo(x,112)}
    else c.arc(x,y,6,0,2*Math.PI)
    c.fillStyle=fixedColor??pressureColor(current);c.fill()
    return [x,Math.max(y,116)]
  }
  function sample(values, t) {
    const i = Math.floor(t)
    return values[i] + (t-i) * (values[Math.ceil(t)] - values[i])
  }
  // Cue Hermes as each region's wage share falls fastest.
  function drop(values,race) {
    let end=1
    for(let i=2;i<values.length;i++){
      if(values[i-1]-values[i]>values[end-1]-values[end])end=i
    }
    const yearTime=i=>seconds*(.025+.835*(race ? i*.86/7 : i/15))
    return [yearTime(end-1)-.38,yearTime(end)+.55]
  }
  const reactions={}
  for(const cut of ['A','D']){
    const rows=Object.values(econ[cut])
    const us=drop(rows.map(r=>r.wages/r.trillion),cut==='D')
    const row=drop(rows.map(r=>r.row_wages/r.row_trillion),cut==='D')
    row[0]=Math.max(row[0],us[1])
    reactions[cut]={us,row}
  }
  function react(image,[start,end],time,x,y,side) {
    if(time<=start || time>=end)return
    const t=(time-start)/(end-start)
    const up = Math.min(1,(time-start)/.22,(end-time)/.22)
    const size=.67
    c.save();c.translate(x,y);c.scale(side*size,size)
    c.beginPath();c.rect(-39,-72,78,72);c.clip()
    c.translate(0,-55*up);c.rotate(.17*Math.sin(11*t)-.08)
    c.drawImage(image,-26,0,52,57)
    c.scale(side,1)
    if(t>.18 && t<.76)text(t<.42?'?':'!',23*side,17,24,red,'center',true)
    c.restore()
  }
  return (cut, progress, beat, dancer, overlay, hermes, shift=0, animate=true) => {
    const race = cut === 'D', abroad = cut === 'R', plan = race?'D':'A'
    const s = series('turchin',race?'us_race':'us_plan_a')
    // Race lingers on 2031 before the break.
    const elapsed = clamp((progress - .025) / .835)
    const span = race ? 10 : 15
    const year = race ? (elapsed < .86 ? 7*elapsed/.86 : 7+3*(elapsed-.86)/.14) : span*elapsed
    const broken = race && year >= 7
    const rows=Object.values(econ[plan])
    const offset = Math.min(year,rows.length-1)
    const t = Math.min(offset, s.years.length-1)
    const metric = key => sample(rows.map(row => row[key]),offset)
    const psi = sample(s.central,t)
    const pct = 100*metric('wages')/metric('trillion')
    const rowPct = 100*metric('row_wages')/metric('row_trillion')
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
    c.lineCap = 'round'; c.lineJoin = 'round'
    rect(0,0,730,720,broken ? '#ffe0db' : paper)
    rect(0,0,730,76,accent)
    text('INSTABILITY',20,57,53,paper,'left',false,343)
    text('AI 2040',382,33,20,paper)
    text(race ? 'Plan D · Race' : abroad ? 'Plan A · Rest of world' : 'Plan A · US dividend',382,56,16,paper,'left',false,151)
    rect(550,17,158,42,paper)
    text(broken ? 'LAST: 2032' : date,629,47,broken?22:25,accent,'center',true)
    text('Pressure for unrest',25,106,23,accent)
    text('Turchin PSI  /  2025 = 1×',492,105,16,grey,'right',false,224)
    for (const v of [0,1,3,6]) {
      const y = 256-v*23
      text(v+'×',42,y+5,14,grey,'right',true)
      line([[52,y],[492,y]],v===1||v===3 ? '#858980' : '#d2d2c7',1,v===1||v===3)
    }
    // Same anchor as the main study: Turchin (2013) rescaled to the 2025 level.
    text('US 1860 Civil War ≈ 3×',58,256-3*23-5,13,grey,'left',false,190)
    for (let i=0;i<=span;i+=race?2:5) text(2025+i,52+440*i/span,278,14,grey,'center',true)
    line([[52+440*offset/span,116],[52+440*offset/span,256]],'#aaa99e',1,true)
    function readPSI(y,name,value,dashed,color=pressureColor(value)) {
      line([[527,y-6],[550,y-6]],color,4,dashed)
      text(name,560,y,16,ink,'left',false,147)
      const size=abroad?33:42
      text(multiple(value),525,y+size,size,color)
    }
    let point
    if(abroad){
      for(const [i,[name,values,color,dashed]] of rowCases.entries()){
        point=graph(values,year,span,dashed,color)
        readPSI(107+66*i,name,sample(values,year),dashed,color)
      }
    } else if (race) {
      point=graph(s.central,t,span)
      if (year>6) {
        // After 2031 the model has no answer, so continue the 2030-31 slope as a dotted trend.
        const v=s.central, last=v.length-1, slope=v[last]-v[last-1]
        const X=i=>52+440*i/span, upto=Math.max(last,year)
        line([[X(last),256-23*v[last]],[X(upto),256-23*(v[last]+slope*(upto-last))]],red,4,true)
      }
      if (broken) {
        const v=s.central, last=v.length-1, trend=v[last]+(v[last]-v[last-1])*(year-last)
        line([[527,120],[550,120]],red,4,true)
        text('US · trend',560,126,16,ink,'left',false,147)
        text('~'+multiple(trend),525,168,42,red)
      } else readPSI(126,year>6 ? 'US · 2031' : 'United States',psi,false)
      const participation=metric('participation')
      heading('work','Adults with a job',525,211,180)
      text(participation.toFixed(1)+'%',525,250,37,accent)
      participationIcons(participation,accent)
    } else {
      // The same US economy without the dividend: calm streets depend on the handout continuing.
      const noDiv=series('turchin','us_no_div').central
      graph(outside.central,year,span,true,red)
      graph(noDiv,year,span,false,'#7a1022')
      point=graph(s.central,t,span)
      const size=33
      for(const [i,[name,value,color,dashed]] of [
        ['US with dividend',psi,pressureColor(psi),false],
        ['US if dividend stops',sample(noDiv,year),'#7a1022',false],
        ['Non-US · aid only',sample(outside.central,year),red,true],
      ].entries()){
        line([[527,101+66*i],[550,101+66*i]],color,4,dashed)
        text(name,560,107+66*i,16,ink,'left',false,147)
        text(multiple(value),525,107+66*i+size,size,color)
      }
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
      // A system alarm, not a headline: the model has no answer once wages reach zero.
      const flash=Math.floor(time*4)%2 && effects
      if(flash)rect(0,296,730,51,paper)
      text('⚠ OUTSIDE MODEL RANGE  /  PSI = NaN',365,330,25,flash?warning:paper,'center',true,690)
    } else {
      const cueTime = !race && year>6 && year<7 ? 7 : year
      const cue = cues[cut].findLast(([i]) => cueTime>=i)
      if (cue) {
        const [,tag,caption]=cue
        rect(14,306,126,31,tag==='BREAKING'?red:'#3d4654')
        text(tag,77,330,21,paper,'center',true,116)
        text(caption,154,331,25,paper,'left',false,562)
      }
    }
    // Move meters out of the dancer's path without stretching their scales.
    const left=25-19*clamp((-shift-35)/60)
    const right=535+19*clamp((shift-35)/42)
    const prefix=abroad?'row_':''
    const local=key=>metric(prefix+key)
    outputShares(left,cut,local,local('trillion')/rows[0][prefix+'trillion'])
    if (!race) incomeMix(left,abroad,metric)
    const regions=[['US',pct,'us'],['Non-US',rowPct,'row']]
    if(abroad)regions.reverse()
    for(const [i,[name,share,cue]] of regions.entries()){
      const top=375+115*i, color=share<50?red:ink
      // The main study's second model: human economic power, read as wages / GDP (Ross 2001).
      heading('work',name+' labour share',right,top,166)
      text('of GDP',right,top+37,15,grey,'left',false,48)
      const label=share<.01?'<0.01%':share.toFixed(share<1?2:1)+'%'
      text(share<50?corrupt(label,2+i):label,right+166,top+39,36,color,'right',false,112)
      if(watch)react(hermes,reactions[plan][cue],time,right+22,top+44,-1)
      for(let j=0;j<100;j++){
        const x=right+j%20*8.4, y=top+49+Math.floor(j/20)*8
        rect(x,y,6.4,6,'#d5d4cb');rect(x,y,6.4*clamp(share-j),6,color)
      }
    }
    text('Labour share today (ILO)',right,596,16,grey,'left',false,166)
    for (const [i,name,code] of [[0,'Australia','AUS'],[1,'Qatar','QAT'],[2,'Venezuela','VEN']]) {
      const v=benchmark(code), color = code!=='AUS' && regions[0][1]<v ? red : grey
      text(name,right,617+i*21,16,color)
      text(v.toFixed(1)+'%',right+166,617+i*21,17,color,'right',true)
    }
    rect(0,670,730,50,accent)
    if (dancer === 'chika' || dancer === 'vrm') overlay()
    else if (dancer !== 'none') dance(c,beat,progress,point,broken,dancer === 'claudia' ? hermes : null)
    const end = broken ? `${date} / NO NEW DATA` : abroad ? 'REST OF WORLD' : 'AI 2040 / US CENTRAL'
    // Keep lettering in front of the dancers as they step onto the bar.
    c.strokeStyle=accent; c.lineWidth=5
    c.font='bold 20px monospace'; c.textAlign='left'; c.strokeText(site,25,705,421)
    text(site,25,705,20,paper,'left',true,421)
    c.font='bold 16px monospace'; c.textAlign='right'; c.strokeText(end,705,704)
    text(end,705,704,16,paper,'right',true)
  }
}
