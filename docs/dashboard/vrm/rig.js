import * as T from 'three'
import {GLTFLoader} from './lib/GLTFLoader.js'
import {VRMLoaderPlugin} from './lib/three-vrm.js'
import {costume} from './costume.js'

const asset = name => new URL(name, import.meta.url).href
const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
gl.setSize(620,684)
const scene=new T.Scene(), camera=new T.OrthographicCamera(-.865,.865,1.79,-.12,.01,12)
camera.position.set(0,.84,5); camera.top-=.84; camera.bottom-=.84; camera.updateProjectionMatrix()
const light=new T.DirectionalLight(0xffffff,1.6);light.position.set(2,4,4)
scene.add(light,new T.HemisphereLight(0xfffafa,0xe0e6ff,.94))
const loader=new GLTFLoader().register(p=>new VRMLoaderPlugin(p))
const [model,d]=await Promise.all([loader.loadAsync(asset('sample.vrm')),fetch(asset('motion.json')).then(r=>r.json())])
const vrm=model.userData.vrm
scene.add(vrm.scene); vrm.scene.traverse(o=>{o.frustumCulled=false})
const vec=(...a)=>new T.Vector3(...a), quat=()=>new T.Quaternion()
const bone=name=>vrm.humanoid.getNormalizedBoneNode(name)
const pos=o=>o.getWorldPosition(vec()), rot=o=>o.getWorldQuaternion(quat())
const delta=(a,b)=>a.clone().sub(b)
const local=(o,q)=>o.quaternion.copy(rot(o.parent).invert().multiply(q))
const hip=bone('hips'), scale=pos(hip).y
const animateClothes=costume(vrm,bone)
const limbs=[]
for(const side of ['left','right']) for(const arm of [false,true]) {
  const part=arm?'Arm':'Leg', end=arm?'Hand':'Foot'
  const a=bone(side+'Upper'+part), b=bone(side+'Lower'+part), c=bone(side+end)
  // Match the visible skeleton to the IK chain without enlarging hands or shoes.
  const length = arm ? 1.13 : 1.10
  for (const joint of [a, vrm.humanoid.getRawBoneNode(side+'Upper'+part)]) joint.scale.multiplyScalar(length)
  for (const joint of [c, vrm.humanoid.getRawBoneNode(side+end)]) joint.scale.divideScalar(length)
  const u=delta(pos(b),pos(a)),v=delta(pos(c),pos(b))
  limbs.push({side,arm,tag:side[0].toUpperCase()+side.slice(1)+end,a,b,c,u,v,L:u.length(),M:v.length(),sign:side==='left'?1:-1})
}
// Unity goal positions are relative to the centre of mass. Reflect the X axis for VRM 1.0.
let i=0
const value=k=>d[k][i]
const point=k=>vec(-value(k+'.x'),value(k+'.y'),value(k+'.z'))
const turn=k=>new T.Quaternion(value(k+'.x'),-value(k+'.y'),-value(k+'.z'),value(k+'.w')).normalize()
function solve({a,b,c,u,v,L,M},target,pole,orientation){
  const start=pos(a), axis=delta(target,start), dist=T.MathUtils.clamp(axis.length(),Math.abs(L-M)+.001,L+M-.0001)
  axis.normalize();pole.addScaledVector(axis,-axis.dot(pole)).normalize()
  const along=(dist*dist+L*L-M*M)/(2*dist)
  const first=axis.clone().multiplyScalar(along).addScaledVector(pole,Math.sqrt(Math.max(0,L*L-along*along)))
  const second=axis.clone().multiplyScalar(dist).sub(first)
  const q=quat().setFromUnitVectors(u.clone().normalize(),first.normalize())
  local(a,q)
  const lower=quat().setFromUnitVectors(v.clone().applyQuaternion(q).normalize(),second.normalize()).multiply(q)
  local(b,lower);local(c,orientation)
}
const footRest=new T.Quaternion(-.5,-.5,.5,.5).invert()
const wristRest=new T.Quaternion().setFromAxisAngle(vec(0,0,1),Math.PI)
const offset = Math.round(10.910625*30)
export const travel = n => Math.round(139*(.19-d['RootT.x'][offset+n]))
const rad=Math.PI/180
function pose(time){
  i=offset+Math.round(time*30)
  const root=point('RootT'),q=turn('RootQ')
  // Track the hips here and composite the full walk in dashboard coordinates.
  hip.position.set(0,.9394*root.y+.036,0);hip.quaternion.copy(q)
  camera.zoom=.886+.016*root.z
  camera.position.y=.84/camera.zoom;camera.updateProjectionMatrix()
  for(const [key,name,f] of [['Spine','spine',30],['Chest','chest',28],['Neck','neck',37],['Head','head',38]]){
    const head=name==='neck'||name==='head'
    const m=k=>value(key+' '+k)*rad*f*1.15
    bone(name).rotation.set(-m(head?'Nod Down-Up':'Front-Back'),-m(head?'Turn Left-Right':'Twist Left-Right'),m(head?'Tilt Left-Right':'Left-Right'),'YXZ')
  }
  for(const l of limbs){
    const {arm,tag,sign:s,side}=l
    const target=point(tag+'T').multiplyScalar(arm ? scale : .9394).applyQuaternion(q).add(hip.position)
    const orientation=q.clone().multiply(turn(tag+'Q'))
    if(arm){
      target.y+=.19*(target.y-hip.position.y-.29)
      target.x+=.20*(target.x-hip.position.x)
      // Keep crossed wrists in front of this avatar's looser shirt.
      const reach=point(tag+'T')
      const nearBody=1-T.MathUtils.smoothstep(Math.abs(reach.x),.09,.245)
      const clearance=nearBody*T.MathUtils.smoothstep(reach.z,-.115,.04)*Math.max(0,.26-reach.z)
      target.add(vec(0,0,clearance).applyQuaternion(q))
      if(s===1)orientation.multiply(wristRest)
      const dir=vec(s,0,0).applyQuaternion(orientation)
      const pole=vec(.92*s,-.86,.15*nearBody-.32).applyQuaternion(q).addScaledVector(dir,-.58)
      solve(l,target,pole,orientation)
      for(const finger of ['Index','Middle','Ring','Little']) for(const [j,joint] of ['Proximal','Intermediate','Distal'].entries()){
        const curl=1-T.MathUtils.clamp(value(tag+'.'+finger+'.'+(j+1)+' Stretched'),-1,1)
        bone(side+finger+joint).rotation.z=-s*curl*.65
      }
    }else{
      orientation.multiply(footRest)
      target.y+=.057
      const pole=vec(s*.12,0,1).applyQuaternion(q)
      solve(l,target,pole,orientation)
    }
  }
  const face=vrm.expressionManager
  for(const [key,name] of [['Ah','aa'],['Oh','oh'],['U','ou'],['Ch','ih']])face.setValue(name,value('blendShape.'+key)/100)
  face.setValue('blink',Math.max(value('blendShape.Blink'),value('blendShape.Blink Happy'))/100)
  face.setValue('happy',.18)
}
let last=-1, lastRace=false
function frame(n,race){
  const time=n/30
  pose(time)
  animateClothes(time,(n-last)/30,race)
  if(last<0||n<last||n-last>4){
    vrm.humanoid.update();vrm.scene.updateMatrixWorld(true);vrm.springBoneManager.reset()
  }
  vrm.update(T.MathUtils.clamp((n-last)/30,0,1/30));last=n;lastRace=race
  gl.render(scene,camera)
}
export function renderRig(ctx,n,race=false){
  if(last!==n||lastRace!==race) frame(n,race)
  ctx.drawImage(gl.domElement,210+travel(n),347,310,342)
}
