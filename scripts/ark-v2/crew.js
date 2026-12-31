// Animated ink-and-wash cutouts. World-space origin is at the soles.
import * as T from 'three'

export function soldier(kind='beret', seed=0) {
  const crew=new T.Group(), c=document.createElement('canvas')
  c.width=c.height=480
  const g=c.getContext('2d'), map=new T.CanvasTexture(c)
  map.colorSpace=T.SRGBColorSpace
  map.generateMipmaps=false; map.minFilter=T.LinearFilter
  const paper=new T.Mesh(new T.PlaneGeometry(2.04,2.04).translate(0,.85,0),
    new T.MeshBasicMaterial({map,side:T.DoubleSide,alphaTest:.28,transparent:true,toneMapped:false}))
  paper.material.forceSinglePass=true
  paper.castShadow=true; paper.receiveShadow=false
  crew.add(paper); crew.name=kind+' '+seed
  const {sin,cos,max,abs,PI}=Math, ink='#211a25', gold='#dfb970', shade='#32283977'
  function shape(p,fill,stroke=ink,l=3.4){
    if(fill){g.fillStyle=fill; g.fill(p)}
    if(stroke){g.lineWidth=l; g.strokeStyle=stroke; g.stroke(p)}
  }
  const d=(p,...a)=>shape(new Path2D(p),...a)
  function oval(x,y,w,h,...a){
    let p=new Path2D();p.ellipse(x,y,w,h,0,0,PI*2);shape(p,...a)
  }
  function grad(a,b,c,x=-31,y=0,w=36,z=0){
    let m=g.createLinearGradient(x,y,w,z)
    m.addColorStop(0,a);m.addColorStop(.31,b);m.addColorStop(1,c)
    return m
  }
  function at(x,y,r=0,sx=1,sy=1){g.save();g.translate(x,y);g.rotate(r);g.scale(sx,sy)}
  const end=()=>g.restore()
  const helmet=kind==='helmet', mech=kind==='mechanic', lead=kind==='beret'&&seed%3===0
  const coat=helmet?grad('#d7cf9c','#899264','#3e4843'):mech?grad('#ceb68c','#956d53','#573b38'):
    seed%2?grad('#f5d891','#b69d6d','#656248'):grad('#efdca0','#989359','#545838')
  const cloth=helmet?'#656e4d':mech?'#835843':'#888054'
  const leather=grad('#675349','#382931','#191723',-12,0,10,0)
  function body(){
    d('M-18 86 Q-34 100 -36 132 C-37 170 28 180 34 141 Q35 106 20 87 Z',coat)
    d('M-31 116 Q-39 155 -11 158',null,'#ffefb77d',2.5)
    d('M-9 92 L-11 140 M-5 92 L-7 140 M-32 133 L-22 136 M25 138 L31 135',null,shade,1.2)
    d('M-22 91 L-12 105 L-6 97 L4 106 L15 91',cloth,shade,1.3)
    for(const s of [-1,1]){
      at(s*19,111,-s*.13,s,1)
      d('M-10 0 H9 L10 19 H-9 Z','#dccea332',shade,1)
      d('M-10 0 H9 V5 L0 9 L-10 5Z',cloth,shade,1)
      oval(0,5,1,1,gold,shade,.7)
      end()
    }
    if(helmet||mech)d('M18 93 L-28 137 L-20 141 L25 98Z','#554536',ink,1)
    else d('M10 111 L25 108 L25 112 L11 115 Z','#923934',ink,.65)
    d('M-35 134 Q-3 143 34 135 L33 143 Q-2 151 -34 142 Z',leather,ink,1.6)
    d('M-12 138 H1 V147 H-12 Z',gold,ink,1.5)
    d('M-9 141 H-2 V144 H-9Z','#795035',null)
    if(lead||mech) {
      d('M-25 89 Q-1 98 22 89 L20 97 Q0 105 -25 97 Z',lead?'#454b6c':'#933c2a',ink,1.7)
      d('M10 96 L19 95 L24 113 L17 111 L14 115 Z',lead?'#575f83':'#ae4c35',ink,1.4)
    }
  }
  function hat(){
    if(helmet){
      d('M-39 -4 Q-35 -43 1 -43 Q32 -43 38 -10 Q46 -5 45 0 Q43 6 21 3 Q-5 1 -25 7 Q-51 14 -39 -4 Z',coat)
      d('M-37 -9 Q-5 -4 36 -16 L37 -11 Q0 1 -38 -4 Z',leather,ink,1)
      d('M-30 -17 Q-26 -30 -15 -33',null,'#fff3cb8c',3)
      d('M14 -12 L20 -13 L21 -9 L15 -8Z',gold,ink,1)
      if(seed%2){
        g.save();g.clip(new Path2D('M-36 -9 Q-35 -43 1 -43 Q32 -43 36 -16 Q-12 -5 -36 -9'))
        for(let i=-80;i<81;i+=9)for(let s of [-1,1])d('M'+i+' -45 l'+(s*48)+' 46',null,shade,.95)
        g.restore()
      }
    } else {
      d('M-32 -10 C-32 -35 12 -46 31 -34 C41 -28 44 -18 44 -8 Q45 8 26 0 Q-1 9 -31 2 Z',
        grad('#65616b','#363341','#191620'))
      d('M-26 -17 Q-14 -34 12 -33 M-29 -1 Q-3 4 23 -3',null,'#dfdadc46',1.7)
      d('M-22 -13 L-19 -8 L-24 -6 L-21 -4 L-15 -6 L-11 -12 L-16 -11 Z',gold,ink,1)
      if(lead||mech){
        d('M-37 -1 Q-30 -41 1 -39 Q31 -37 35 9',null,ink,5)
        d('M-35 -4 Q-25 -38 -3 -37',null,'#938994',1.4)
        oval(32,9,8,12,leather,ink,2.7)
        oval(32,9,3,7,'#796369',null)
        if(lead){
          d('M33 20 Q31 35 19 30',null,ink,2.3)
          oval(18,29,4.5,2.7,'#433c46',ink,1.2)
        }
        if(mech) {
          d('M-30 -14 L34 -18',null,'#7b6248',4)
          for(let x of [-11,10]){
            oval(x,-16,11,9,'#77674f',ink,2.3)
            oval(x,-16,8,6,'#55757e',ink,1)
            oval(x-3,-18,3,2,'#f5f7ee',null)
          }
        }
      }
    }
  }
  let gaze=0, tilt=0, flex=0, grip=null, reach=0, lean=0
  function face(t,mood,blink){
    const shock=mood==='shock', happy=mood==='happy', worried=mood==='worried', smug=mood==='smug'
    oval(0,5,34,33,grad('#eee2c8','#fff9ea','#cfc3d2'))
    d('M-32 1 Q-25 15 32 11 L30 -6 L-31 -9Z','#58426041',null)
    at(6*gaze,1+2.4*tilt,0,1-.065*abs(gaze),1)
    for(let s of [-1,1]){
      at(12*s,13,0,s,1)
      oval(8,7,4.7,2.5,'#ec827d59',null)
      const brow=happy?-.2:worried?.49:smug?s*.42:-.06
      at(0,shock?-10:worried?-7:-5,brow)
      d('M-6 0 Q-2 -2 6 0',null,lead?'#835b3d':'#42313a',2.2)
      end()
      if(blink||happy)d(happy?'M-6 1 Q0 -8 6 0':'M-5 0 L5 0',null,ink,2.6)
      else if(shock||worried){
        oval(0,0,shock?8:5.2,shock?9:5.5,'#fffef8',ink,2)
        oval(s*gaze*(shock?4.4:2),tilt*2,shock?2.9:3.1,shock?3.3:3.1,ink,null)
        oval(s*gaze*(shock?4.4:2)-s,tilt*2-1,1,1,'#fffdf0',null)
      }else{
        oval(s*gaze*2.55,0,3.6,3.8,ink,null)
        d('M-7 -2 Q-1 -1 6 -2',null,ink,2.7)
      }
      if(!helmet&&!mech&&seed%3===2){
        oval(0,0,9,8,'#7fc8ea18',ink,1.6)
        d('M-3 0 L-12 0 M9 0 L18 -4',null,ink,1.3)
      }
      end()
    }
    if(lead)d('M0 20 Q7 16 13 22 Q5 24 0 22 Q-7 25 -13 22 Q-6 17 0 20Z','#8d5934',ink,1.2)
    at(1.25*gaze,27,0,1,1+.17*sin(t*11))
    if(shock)oval(0,1,4.2,5.2,'#693244',ink,1.8)
    else if(happy){
      d('M-9 -2 L10 -2 Q6 8 0 8 Q-6 8 -9 -2Z','#8c3848',ink,1.7)
      d('M-7 -1 H8 L7 1 H-6Z','#fff',null)
    }else d(worried?'M-7 2 Q-3 -3 6 1':smug?'M-4 0 Q4 4 10 -3':'M-5 0 L5 .25',null,ink,2.3)
    end();end()
    at(gaze*2,flex,helmet?-.05:.04+.046*sin(t*3))
    hat();end()
    if(worried) d('M-25 4 Q-33 16 -25 15 Q-20 14 -25 4Z','#a1c6d6',ink,1.2)
  }
  function leg(s,y,step,lift){
    let x=s*15, foot=x+step
    d('M'+x+' '+(155+y)+' Q'+(x+step*.65+lift)+' 176 '+foot+' '+(212-lift),null,ink,4.4)
    at(foot,213-lift,step*.012,s,1)
    d('M-6 3 L-6 -13 L5 -13 L6 -6 Q16 -5 13 4 Q4 7 -6 5Z',leather,ink,2.2)
    d('M-6 -10 H6 V-23 Q3 -27 -6 -23 Z',coat,ink,2)
    d('M-5 -19 H5 M-5 -15 H5',null,shade,1.2)
    d('M3 -2 L8 -2',null,'#b59d85',1.6)
    end()
  }
  function arm(s,t,action){
    let x=41*s,y=147+sin(t*3+s)*2, elbowX=42*s, elbowY=123
    if(action==='walk'){x+=s*sin(t*10)*22;y-=abs(sin(t*10))*5}
    if(helmet&&action==='idle'&&s===1&&seed===2){
      const f=.5+.5*Math.tanh(sin(2.62*t)*4)
      x=43-24*f;y=147-59*f;elbowX=55;elbowY=120+13*f
    }
    if(action==='idle'&&helmet&&seed===3){
      let d=.5+.5*Math.tanh(4*cos(3*t))
      x=s*(41-13*d);y=147-58*d;elbowX=49*s;elbowY=121
    }
    if(action==='tea'){
      x=18*s+6;y=117-16*cos(t*2.4);elbowY=137;elbowX=44*s
    }
    if(action==='pull'&&s===-1){x=-37;y=137;elbowX=-51;elbowY=118}
    if(action==='pull'&&s===1){
      const a=grip?grip.x:47,b=grip?grip.y:110
      x+=(a-x)*reach;y+=(b+5-y)*reach
      elbowX=s===1?x+18:-19;elbowY=y+20
    }
    if(s===1){
      if(action==='point'){x=74+7*sin(t*4); y=81+10*sin(t*4);elbowX=53;elbowY=109+9*sin(t*4)}
      if(action==='salute'){x=33;y=65+1.6*sin(5*t);elbowX=62;elbowY=85}
      if(action==='wave'){x=57+13*sin(t*10);y=53+4*cos(t*10);elbowX=61;elbowY=88}
    }
    d('M'+(26*s)+' 104 Q'+elbowX+' '+elbowY+' '+x+' '+y,null,ink,4.2)
    at(x,y,Math.atan2(y-elbowY,x-elbowX)-PI/2)
    d('M-5 -1 V-10 H5 V-1Z',cloth,ink,2)
    if(action==='wave'&&s===1){
      d('M-6 -1 L6 -1 L6 11 Q4 17 2 12 L2 15 Q0 18 -2 14 Q-6 16 -6 11 L-10 6 Q-11 1 -6 3Z',leather,ink,2)
      d('M-2 8 L-2 14 M2 8 L2 13',null,'#ac9083',1.1)
    }else d('M-6 -1 L6 -1 L7 4 Q6 10 0 9 Q-8 9 -6 -1Z',leather,ink,2)
    d('M-3 1 V5 M0 1 V6 M3 1 V5',null,'#ac9083',.95)
    if(s===1&&action==='point') d('M-3 4 V16 Q-1 19 1 15 L2 5',leather,ink,1.7)
    end()
  }
  function tea(t){
    at(6,117-16*cos(t*2.4))
    for(let s of [-1,1]){
      at(s*3-2,-15+sin(t*5+s)*2,s*.12-.36)
      d('M0 0 Q5 -6 0 -10 Q-4 -15 1 -20',null,'#ffffff91',1.6)
      end()
    }
    oval(0,6,21,3.5,'#fff4dd',ink,1.5)
    oval(13,-5,5,5,null,ink,2.7)
    oval(13,-5,5,5,null,'#ffe7cc',1.3)
    d('M-13 -12 H13 Q12 7 0 5 Q-12 6 -13 -12Z','#ffefd1',ink,1.5)
    oval(0,-12,13,3,'#7c4326',ink,1.3)
    d('M-11 -7 Q0 -4 11 -7',null,'#5880a0',1.6)
    end()
  }
  const q=new T.Quaternion()
  let last
  crew.userData.pose=(time,emotion='calm',gesture='idle',camera)=>{
    if(camera){
      crew.getWorldQuaternion(q).invert()
      camera.getWorldQuaternion(paper.quaternion).premultiply(q)
    }
    // Hold the ink work on twos, independent of smooth camera moves.
    const pulling=gesture==='pull', f=Math.floor(time*(pulling?30:15))
    const key=[f,emotion,gesture,crew.userData.flip,crew.userData.crop,crew.userData.gaze].join('/')
    if(last===key)return
    last=key
    const t=f/(pulling?30:15)+seed*1.473, step=gesture==='walk'?sin(10*t):0
    const bob=-abs(step)*5+sin(t*3.3)*1.2+(gesture==='pull'?4*sin(t*7):0)
    const shift=Math.tanh(4*sin(t*2.56+.51*seed))
    gaze=crew.userData.gaze??(pulling?.94:gesture==='point'?.81:gesture==='tea'?.23*sin(4*t):.78*shift)
    tilt=pulling?.75:gesture==='tea'?(.6-.39*cos(2.4*t)):sin(t*1.87)*.41
    flex=sin(t*4+.5)+.44*cos(t*7)
    lean=pulling?-.055*cos((time-35.26)*6):emotion==='shock'?-.11+.042*shift:sin(t*2.1)*.046
    if(pulling){
      const stick=crew.parent?.getObjectByName('Ramp release')
      if(stick&&camera){
        // Project the actual 3D lever onto the moving drawing plane, then
        // undo the pose so the hands follow it through the release arc.
        const knob=stick.localToWorld(new T.Vector3(.14,.43,0))
        const eye=camera.getWorldPosition(new T.Vector3())
        paper.worldToLocal(knob);paper.worldToLocal(eye)
        knob.lerp(eye,knob.z/(knob.z-eye.z))
        let x=knob.x*(crew.userData.flip?-1:1)/.0085,y=71-knob.y/.0085-bob
        grip={x:cos(lean)*x+sin(lean)*y,y:149+cos(lean)*y-sin(lean)*x}
      }
      reach=Math.min(1,Math.max(0,Math.min((time-35.17)*8,(35.81-time)*14)))
      if(time<34||time>36)reach=1
    }
    g.setTransform(2,0,0,2,240,0)
    g.clearRect(-120,0,240,240);g.lineCap=g.lineJoin='round'
    at(0,0,0,crew.userData.flip?-1:1)
    if(crew.userData.crop){
      const stop=220-crew.userData.crop/.0085
      g.beginPath();g.moveTo(-120,0);g.lineTo(120,0);g.lineTo(120,stop-17);g.quadraticCurveTo(0,stop+27,-120,stop-17);g.closePath();g.clip()
    }
    for(let s of [-1,1])leg(s,bob,s*step*16,max(0,s*cos(10*t))*14*(gesture==='walk'))
    at(0,149+bob,lean);g.translate(0,-149)
    body()
    at(3*gaze,64+1.5*sin(t*4.2)+tilt*2,.06*sin(t*2.9)+gaze*.085+(emotion==='smug'?-.14:0))
    face(t,emotion,t%3.4<.115&&emotion!=='shock')
    end()
    arm(-1,t,gesture);arm(1,t,gesture)
    if(gesture==='tea')tea(t)
    end();end();map.needsUpdate=true
  }
  crew.userData.pose(0)
  return crew
}
