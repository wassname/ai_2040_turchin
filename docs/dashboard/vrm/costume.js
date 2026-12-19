import * as T from 'three'
const V=(...args)=>new T.Vector3(...args), tau=Math.PI*2
const ink=0x081635, navy=0x11295a, aqua=0x31c7ff, lemon=0xffcf40, milk=0xfff9ef
const paint=(color)=>new T.MeshBasicMaterial({color,side:T.DoubleSide})
function ball(parent,color,x,y,z,w,h,r){
  const o=new T.Mesh(new T.SphereGeometry(1,20,14),paint(color))
  o.position.set(x,y,z);o.scale.set(w,h,r);parent.add(o);return o
}
function wire(parent,points,r,color){
  const line=new T.CatmullRomCurve3(points.map(p=>V(...p)))
  parent.add(new T.Mesh(new T.TubeGeometry(line,18,r,6),paint(color)))
}
// Ring surfaces share vertices along each fold. Positions change each frame, colours don't.
function cloth(parent,n,rows,colour,patches=false){
  const g=new T.BufferGeometry(),p=new T.BufferAttribute(new Float32Array(3*(n+1)*rows),3)
  const index=[], colours=[]
  for(let i=0;i<=n;i++)for(let j=0;j<rows;j++){
    const k=i*rows+j
    colours.push(...new T.Color(colour(i/n,j)).toArray())
    if(i<n&&j+1<rows)index.push(k,k+1,k+rows,k+1,k+rows+1,k+rows)
  }
  g.setIndex(index);g.setAttribute('position',p);g.setAttribute('color',new T.Float32BufferAttribute(colours,3))
  const mesh=new T.Mesh(g,new T.MeshBasicMaterial({vertexColors:true,side:T.DoubleSide}));mesh.frustumCulled=false;parent.add(mesh)
  const fade=patches ? sponsors(mesh,n) : null
  return (fn,beat,race)=>{
    fade?.(beat,race)
    for(let i=0;i<=n;i++)for(let j=0;j<rows;j++)p.setXYZ(i*rows+j,...fn((i/n-.5)*tau,j))
    p.needsUpdate=true
  }
}
const pleatRows=[0,.055,.12,.28,.53,.78,.92,.95,.988,1]
function sponsors(skirt,n){
  // Print on the same vertices as the pleats so the badges bend on kicks.
  const canvas=document.createElement('canvas');canvas.width=3072;canvas.height=768
  const c=canvas.getContext('2d')
  for(let x=512;x<3072;x+=1024){
    c.save();c.translate(x,262);c.scale(1.25,1)
    c.fillStyle='#fffdf1';c.beginPath();c.roundRect(-310,-111,620,222,24);c.fill()
    c.fillStyle='#10193d';c.font='italic 1000 193px Arial, sans-serif'
    c.fillText(['OOM!', 'NaN AI', 'RSI'][(x-512)/1024],-75,69,367)
    c.save();c.translate(-190,0);c.fillStyle='#f34b14'
    for(let i=0;i<9;i++){
      c.rotate(tau/9);c.beginPath();c.roundRect(-13,19,28,i%2?68:81,11);c.fill()
    }
    c.restore();c.translate(0,229)
    for(const sign of [-1,0,1]){
      c.save();c.translate(231*sign,0)
      c.fillStyle=['#ffca25','#fcfff7','#f42854'][sign+1]
      c.beginPath();c.roundRect(-106,-101,212,202,35);c.fill()
      if(sign===0){
        const ring=c.createConicGradient(0,0,0)
        const colours=['#0049ee','#25e0bb','#0b48fc','#e92ce4','#0049ee']
        colours.forEach((v,i)=>ring.addColorStop(i/4,v))
        c.strokeStyle=ring;c.lineWidth=38;c.beginPath();c.arc(0,0,62,0,tau);c.stroke()
      }else{
        c.strokeStyle=sign<0?'#0b183e':'#fff';c.lineWidth=18
        for(let i=0;i<5;i++){
          c.rotate(tau/5);c.beginPath();c.ellipse(0,53,sign<0?47:30,29,sign*.55,0,tau);c.stroke()
        }
      }
      c.restore()
    }
    c.restore()
  }
  for(let i=0;i<96;i++)for(let j=0;j<2;j++){
    c.fillStyle=(i+j)%2?'#07183d':'white';c.fillRect(i*32,610+j*34,32,34)
  }
  const uv=[]
  for(let i=0;i<=n;i++)for(const f of pleatRows)uv.push(i/n,1-f)
  const g=skirt.geometry;g.setAttribute('uv',new T.Float32BufferAttribute(uv,2))
  const flags=canvas.cloneNode(), f=flags.getContext('2d')
  f.drawImage(canvas,0,610,3072,68,0,610,3072,68)
  const us=insignia('US'),cn=insignia('CN')
  for(let x=512;x<3072;x+=1024){
    f.drawImage(us,27,23,458,146,x-442,192,412,222)
    f.drawImage(cn,x+30,192,412,222)
    f.drawImage(insignia(['DOD','Five Eyes','DHS'][(x-512)/1024]),x-153,439,306,125)
    if(x===1536)f.drawImage(insignia('MI5'),x+176,444,238,114)
  }
  function layer(image,order){
    const map=new T.CanvasTexture(image);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
    const print=new T.Mesh(g,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false,
      polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-2}))
    print.frustumCulled=false;print.renderOrder=order;skirt.parent.add(print)
    return print.material
  }
  const companies=layer(canvas,1), governments=layer(flags,2)
  return (beat,race)=>{
    companies.opacity=1-T.MathUtils.smoothstep(beat,32,48)
    governments.opacity=T.MathUtils.smoothstep(beat,38,54)*(race?1-T.MathUtils.smoothstep(beat,52,58):1)
  }
}
function insignia(label){
  const canvas=document.createElement('canvas');canvas.width=512;canvas.height=192
  const c=canvas.getContext('2d')
  if(label==='US'){
    c.fillStyle='#ceddf6';c.fillRect(27,23,458,146)
    c.fillStyle='#c34856'
    for(let i=0;i<13;i+=2)c.fillRect(27,23+i*146/13,458,146/13)
    c.fillStyle='#173e87';c.fillRect(27,23,184,79)
    c.fillStyle='white'
    for(let j=0;j<9;j++)for(let i=0;i<6-j%2;i++)c.fillRect(38+30*i+15*(j%2),27+j*8,6,6)
  }else if(label==='CN'){
    c.fillStyle='#d83133';c.fillRect(0,0,512,192)
    c.scale(512/30,192/20);c.fillStyle='#ffdf48'
    for(const [x,y,r] of [[5,5,3],[10,2,1],[12,4,1],[12,7,1],[10,9,1]]){
      const start=r===3?-tau/4:Math.atan2(5-y,5-x)
      c.beginPath()
      for(let i=0;i<10;i++){
        const a=start+i*tau/10, length=i%2?r*.382:r
        c.lineTo(x+length*Math.cos(a),y+length*Math.sin(a))
      }
      c.fill()
    }
  }else if(label==='Five Eyes'){
    c.fillStyle='#7399cc'
    for(let x=56;x<=456;x+=100){
      c.beginPath();c.moveTo(x-46,96);c.quadraticCurveTo(x,13,x+46,96)
      c.quadraticCurveTo(x,179,x-46,96);c.moveTo(x+25,96);c.arc(x,96,25,0,tau);c.fill('evenodd')
      c.beginPath();c.arc(x,96,11,0,tau);c.fill()
    }
  }else{
    c.fillStyle=label==='NSA'?'#5279ad':'#75a6ff'
    c.textAlign='center';c.font='bold 182px monospace'
    c.fillText(label,256,160,451)
  }
  return canvas
}
function badge(label){
  // Loud white badges, so the pile-up is not subtle.
  const canvas=document.createElement('canvas');canvas.width=512;canvas.height=192
  const c=canvas.getContext('2d')
  c.fillStyle='#fffdf2';c.strokeStyle='#07183d';c.lineWidth=18
  c.beginPath();c.roundRect(12,12,488,168,40);c.fill();c.stroke()
  c.fillStyle='#07183d';c.textAlign='center';c.font='bold 128px Arial, sans-serif'
  c.fillText(label,256,141,440)
  return canvas
}
function agencyPatch(parent,label,width,height,loud=false){
  const map=new T.CanvasTexture(loud?badge(label):insignia(label));map.colorSpace=T.SRGBColorSpace;map.anisotropy=4
  const panel=new T.PlaneGeometry(width,height,12)
  const p=panel.attributes.position
  for(let i=0;i<p.count;i++)p.setZ(i,-3*p.getX(i)**2)
  const patch=new T.Mesh(panel,new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}))
  parent.add(patch)
  return patch
}
function blueEyes(m){
  // Keep the original pupil, lash shadow and catchlights in both eye maps.
  const canvas=document.createElement('canvas'), image=m.map.image
  canvas.width=image.width;canvas.height=image.height
  const c=canvas.getContext('2d');c.drawImage(image,0,0)
  const pixels=c.getImageData(0,0,canvas.width,canvas.height), p=pixels.data
  for(let i=0;i<p.length;i+=4){
    const light=p[i]/255
    p[i]=16+215*light**3
    p[i+1]=Math.min(247,light*372)
    p[i+2]=Math.min(255,light*730)
  }
  c.putImageData(pixels,0,0)
  const map=new T.CanvasTexture(canvas);map.flipY=false;map.colorSpace=m.map.colorSpace
  m.map=m.shadeMultiplyTexture=map;m.needsUpdate=true
}
function widenMouth(g){
  // Stretch the lip seam and mouth interior together without moving the nose or jaw.
  const p=g.attributes.position
  for(let i=0;i<p.count;i++){
    const x=p.getX(i), y=p.getY(i)
    if(p.getZ(i)<.03)continue
    const lip=1-T.MathUtils.smoothstep(Math.abs(y-1.386),.011,.03)
    const width=1+.29*lip*(1-T.MathUtils.smoothstep(Math.abs(x),.02,.045))
    p.setX(i,x*width)
    for(const delta of g.morphAttributes.position)delta.setX(i,delta.getX(i)*width)
  }
  p.needsUpdate=true
}
function cheeks(m){
  // Paint on the face map so the tint follows the mouth and cheek blend shapes.
  const canvas=document.createElement('canvas'), image=m.map.image
  canvas.width=image.width;canvas.height=image.height
  const c=canvas.getContext('2d');c.drawImage(image,0,0);c.scale(canvas.width/1000,canvas.height/1000)
  for(const side of [-1,1]){
    c.save();c.translate(500+side*177,632);c.scale(1,.57)
    const tint=c.createRadialGradient(0,0,4,0,0,116)
    tint.addColorStop(0,'#ff746bc9');tint.addColorStop(.63,'#ff91897d');tint.addColorStop(1,'#ff827900')
    c.fillStyle=tint;c.fillRect(-120,-120,240,240);c.restore()
    c.fillStyle='#bb64578a'
    for(const [x,y] of [[62,636],[88,625],[102,643],[119,628],[141,641]]){
      c.beginPath();c.arc(500+x*side,y,3,0,tau);c.fill()
    }
  }
  c.fillStyle='#be3c36';c.beginPath();c.ellipse(500,757,61,6,0,0,tau);c.fill()
  const map=new T.CanvasTexture(canvas);map.flipY=false;map.colorSpace=m.map.colorSpace
  m.map=map;m.needsUpdate=true
}
export function costume(vrm,bone){
  const head=bone('head'), chest=bone('upperChest'), hips=bone('hips')
  const atRest=(joint,xyz)=>{
    const root=new T.Group();root.position.copy(joint.worldToLocal(V(...xyz)));joint.add(root);return root
  }
  // Paint the sock cuffs in rest coordinates so they bend with the knees.
  vrm.scene.traverse(o=>{
    if(!o.isMesh)return
    for(const m of [o.material].flat()){
      if(m.name==='EyeIris_00_EYE')blueEyes(m)
      if(m.name==='Face_00_SKIN'||m.name==='FaceMouth_00_FACE')widenMouth(o.geometry)
      if(m.name==='Face_00_SKIN')cheeks(m)
      if(m.name.startsWith('Hair'))m.visible=false
      if(m.name==='Body_00_SKIN'){
        const g=o.geometry, p=g.attributes.position, skin=[], socks=[]
        // Tuck the base mesh under the fitted shirt at the waist.
        for(let i=0;i<p.count;i++)if(p.getY(i)>.9 && p.getY(i)<1.12)p.setX(i,p.getX(i)*.78)
        p.needsUpdate=true
        for(let i=0;i<g.index.count;i+=3){
          const a=g.index.getX(i),b=g.index.getX(i+1),c=g.index.getX(i+2)
          const part=p.getY(a)<.76?socks:skin
          part.push(a,b,c)
        }
        g.setIndex(skin.concat(socks));g.clearGroups()
        g.addGroup(0,skin.length,0);g.addGroup(skin.length,socks.length,1)
        const uv=new T.BufferAttribute(new Float32Array(2*p.count),2)
        for(let i=0;i<p.count;i++)uv.setXY(i,p.getY(i),.5)
        g.setAttribute('uv1',uv)
        const stripe=document.createElement('canvas');stripe.width=1000;stripe.height=1
        const c=stripe.getContext('2d')
        c.fillStyle='#eed2c4';c.fillRect(0,0,1000,1)
        c.fillStyle='#171c31';c.fillRect(0,0,590,1)
        c.fillStyle='#ffcf40';c.fillRect(565,0,14,1)
        const map=new T.CanvasTexture(stripe);map.channel=1;map.colorSpace=T.SRGBColorSpace
        o.material=[m,new T.MeshStandardMaterial({map,roughness:.92})]
      }
      if(m.name.startsWith('Tops')){
        m.color.set('#1555e2')
        const p=o.geometry.attributes.position
        for(let i=0;i<p.count;i++){
          const taper=1-.23*Math.exp(-(((p.getY(i)-1.03)/.113)**2))
          p.setX(i,p.getX(i)*taper)
        }
        p.needsUpdate=true
      }
      if(m.name.startsWith('Bottoms'))m.color.set('#143497')
    }
  })
  const face=atRest(head,[0,1.46,-.012])
  const hair=cloth(face,160,13,(u,j)=>{
    const a=(u-.5)*tau
    if(a>-.72&&a<-.39)return j===4?0x9ff7ff:0x1fafff
    if(j===4)return Math.cos(20*a)>.45?0x2c5084:0x1b3463
    if(j>7)return Math.cos(17*a)>.32?0x18386b:ink
    return [ink,navy,navy,ink,navy,ink,ink,navy][j]
  })
  const star=new T.Shape()
  for(let i=0;i<16;i++){
    const r=i%2?.016:.032, x=r*Math.cos(i*tau/16),y=r*Math.sin(i*tau/16)
    if(i)star.lineTo(x,y);else star.moveTo(x,y)
  }
  const clip=new T.Mesh(new T.ExtrudeGeometry(star,{depth:.004,bevelEnabled:false}),paint(aqua))
  clip.position.set(.093,.052,.09);clip.rotation.y=.78;face.add(clip)
  wire(face,[[.115,-.012,.041],[.093,-.048,.078],[.06,-.063,.094],[.034,-.066,.098]],.0035,ink)
  ball(face,ink,.034,-.066,.098,.012,.008,.009)
  // Anchor each bracelet to the forearm, just above the wrist joint.
  for(const side of ['left','right']){
    const band=new T.Mesh(new T.TorusGeometry(.026,.009,8,24),paint(lemon))
    band.position.copy(bone(side+'Hand').position).multiplyScalar(.91)
    band.rotation.y=Math.PI/2
    bone(side+'LowerArm').add(band)
  }
  const neck=atRest(chest,[0,1.275,0])
  for(const s of [-1,1]){
    ball(neck,milk,s*.044,.003,.053,.064,.044,.022).rotation.z=s*.37
    const wing=new T.Shape()
    wing.moveTo(0,0);wing.bezierCurveTo(.081,.054,.094,.074,.085,.006)
    wing.bezierCurveTo(.088,-.052,.074,-.058,0,0)
    const ribbon=new T.Mesh(new T.ExtrudeGeometry(wing,{depth:.008,bevelSize:.003,bevelThickness:.003,bevelSegments:2}),paint(lemon))
    ribbon.position.set(0,-.04,.128);ribbon.scale.x=s;neck.add(ribbon)
    wire(neck,[[s*.015,-.04,.141],[s*.045,-.038,.141],[s*.062,-.032,.141]],.003,0xf49710)
    const tail=ball(neck,lemon,s*.025,-.076,.134,.015,.043,.007)
    tail.rotation.z=s*.54
  }
  ball(neck,0xff8e18,0,-.04,.134,.022,.022,.021)
  const shirt=atRest(bone('chest'),[0,1.103,.139])
  const cia=agencyPatch(shirt,'CIA',.113,.05)
  const back=atRest(bone('chest'),[0,1.093,-.1]);back.rotation.y=Math.PI
  const mss=agencyPatch(back,'MSS',.143,.061)
  const barrette=new T.Group();barrette.position.set(0,.056,-.16);barrette.rotation.y=Math.PI;face.add(barrette)
  const china=agencyPatch(barrette,'CN',.097,.065)
  const flag=agencyPatch(face,'US',.081,.047)
  flag.position.set(.024,.058,.138);flag.rotation.z=.09
  const nsa=agencyPatch(face,'NSA',.105,.045)
  nsa.position.set(.008,.097,.115);nsa.rotation.x=-.43
  // The joke escalates: one more agency per beat until the outfit is mostly patches.
  const mid=(a,b,dz,t=.5)=>{
    const p=bone(a).getWorldPosition(V()).lerp(bone(b).getWorldPosition(V()),t);p.z+=dz;return p.toArray()
  }
  const pile=[
    ['FBI',hips,[-.07,.975,.15]], ['MI5',hips,[.07,.975,.15]],
    ['GCHQ',bone('leftUpperArm'),mid('leftUpperArm','leftLowerArm',.04,.8)],
    ['MI6',bone('rightUpperArm'),mid('rightUpperArm','rightLowerArm',.04,.8)],
    ['Five Eyes',bone('chest'),[0,1.05,.14]],
    ['ASIO',bone('chest'),[-.07,1.16,.125]], ['CSIS',bone('chest'),[.07,1.16,.125]],
    ['DIA',bone('leftLowerArm'),mid('leftLowerArm','leftHand',.04)],
    ['NRO',bone('rightLowerArm'),mid('rightLowerArm','rightHand',.04)],
    ['GCSB',hips,[-.11,.92,.13]], ['ODNI',hips,[.11,.92,.13]],
    ['DHS',bone('leftLowerLeg'),mid('leftLowerLeg','leftFoot',.06)],
    ['NGA',bone('rightLowerLeg'),mid('rightLowerLeg','rightFoot',.06)],
    ['GOV INT',hips,[0,.905,.155]],
  ].map(([label,joint,xyz])=>agencyPatch(atRest(joint,xyz),label,.14,.053,true))
  const skirt=cloth(hips,128,10,(u,j)=>{
    if(j===0||j===1||j===9)return ink
    if(j===7)return milk
    if(j===8)return aqua
    return [0x1046af,0x226eff,0x3b94ff,0x246cef,0x154dcf,0x1541ab,0x0e3895,0x1042a6][Math.round(u*128)%8]
  },true)
  const knees=['left','right'].map(s=>bone(s+'LowerLeg'))
  const belt=atRest(hips,[0,1.026,.139]);ball(belt,lemon,0,0,0,.022,.017,.013)
  const rawHead=vrm.humanoid.getRawBoneNode('head');rawHead.scale.multiplyScalar(1.16)
  face.scale.setScalar(1.16);face.position.multiplyScalar(1.16)
  let previous=0, swing=0, speed=0, lag=0, velocity=0, lastYaw=0
  return (t,delta,race=false)=>{
    const beat=t*178/60
    // Costume cues follow the music, not a forecast of agency involvement.
    flag.material.opacity=china.material.opacity=T.MathUtils.smoothstep(beat,28,36)
    // Slower plans give agencies time to attach themselves; in the race the AIs take over and every badge fades.
    const ousted=race?1-T.MathUtils.smoothstep(beat,52,58):1
    flag.material.opacity*=ousted;china.material.opacity*=ousted
    cia.material.opacity=mss.material.opacity=ousted*T.MathUtils.smoothstep(beat,38,45)
    nsa.material.opacity=ousted*T.MathUtils.smoothstep(beat,46,50)
    pile.forEach((patch,i)=>patch.material.opacity=race?0:T.MathUtils.smoothstep(beat,50+i*.95,51+i*.95))
    back.visible=back.getWorldDirection(V()).z>.5
    barrette.visible=barrette.getWorldDirection(V()).z>.45
    const phi=hips.rotation.y, change=Math.atan2(Math.sin(phi-previous),Math.cos(phi-previous))
    previous=phi
    if(delta<=0||delta>.15){speed=0;swing=0}
    else {speed=.76*speed-.22*swing-.32*change;swing=T.MathUtils.clamp(swing+speed,-.65,.65)}
    const forward=head.getWorldDirection(V()), yaw=Math.atan2(forward.x,forward.z)
    if(delta<=0||delta>.15)lag=velocity=0
    else {
      velocity=.79*velocity-.19*lag+.14*Math.sin(yaw-lastYaw)
      lag=T.MathUtils.clamp(lag+velocity,-.135,.135)
    }
    lastYaw=yaw
    hair((a,j)=>{
      const fringe=Math.abs(a)<.82, back=T.MathUtils.smoothstep(Math.abs(a),.82,1.86)
      const f=Math.max(0,(j-7)/5), wave=.014*Math.sin(t*9+Math.cos(a)*2-2*f)
      const tip=fringe?.023+.003*Math.cos(a*15):-.18-.136*back+.014*Math.cos(13*a)
      const r=[0,.36,.68,.9,.99,1.03,1.045,1.065][j]??1.065+.13*f
      const y=[.16,.154,.134,.10,.078,.058,.047,.038][j]??.038+f*(tip-.038)
      const bend=fringe?0:f*f*(lag+wave+.055*swing)
      return [.119*r*Math.sin(a)+bend,y+Math.abs(bend)*.27,.135*r*Math.cos(a)-.011-back*f*(.058+Math.abs(bend)*.4)]
    })
    const legs=knees.map(o=>hips.worldToLocal(o.getWorldPosition(V())))
    // Flare around kicks but keep both knees visible.
    skirt((a,j)=>{
      const f=pleatRows[j]
      const angle=a+swing*f*f*.48, x=Math.sin(angle),z=Math.cos(angle)
      const ripple=.012*Math.cos(16*a)+.02*Math.sin(a*3+t*8)+.04*swing*x
      const flare=T.MathUtils.smoothstep(f,.04,.37)
      let radius=.108+.176*f**1.1+f*flare*(ripple+.074*Math.abs(swing))
      let lift=0
      for(const leg of legs){
        const forward=x*leg.x+z*leg.z, across=x*leg.z-z*leg.x
        const w=T.MathUtils.smoothstep(forward,.12,.31)*(1-T.MathUtils.smoothstep(Math.abs(across),.07,.31))
        const rise=w*Math.max(0,leg.y+.39)
        lift=Math.max(lift,rise)
        radius=Math.max(radius,.108+(forward+.09-.108)*f*w*flare)
      }
      const y=.14-.423*f+f*f*ripple+lift*f*.73
      return [radius*x+.026*f*swing,y,.012+(radius+.026-.044*f)*z]
    },beat,race)
  }
}
