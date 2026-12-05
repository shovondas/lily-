"""Lilium Orientalis - Python দিয়ে পাপড়ির 3D মেশ তৈরি করে HTML (three.js) অ্যানিমেশনে বসায়।
চালানোর নিয়ম:  python generate_lily.py   ->  lily.html তৈরি হবে"""
import json
import numpy as np

def petal_mesh(nu=24, nv=11):
    """একটি লিলি পাপড়ির পৃষ্ঠতল: অক্ষ = (বক্রতা, দৈর্ঘ্য, প্রস্থ)"""
    u = np.linspace(0, 1, nu)
    v = np.linspace(-1, 1, nv)
    U, V = np.meshgrid(u, v, indexing="ij")
    hw = 0.46 * np.sin(np.pi * U ** 0.8) ** 0.85 + 0.04 * (1 - U)   # অর্ধ-প্রস্থ
    Z = V * hw
    Y = U * 1.3
    X = (-1.4 * Z ** 2 * (0.4 + U)                 # পেয়ালার মতো বাঁকানো
         + 1.8 * np.clip(U - 0.5, 0, None) ** 2    # ডগা বাইরে উল্টে যাওয়া
         - 0.05 * (1 - np.abs(V)) * U              # মাঝের শিরা
         + 0.035 * np.sin(U * 16) * np.abs(V) ** 2)  # কিনারার ঢেউ
    # রং: সাদা -> গোড়ায় সবুজাভ -> মাঝে গোলাপি ফোঁটা
    col = np.ones(U.shape + (3,)) * 0.97
    def mix(c, f):
        f = np.clip(f, 0, 1)[..., None]
        return col * (1 - f) + np.array(c) * f
    col = mix((0.72, 0.9, 0.5), 1 - U / 0.18)
    f = np.exp(-((U - 0.33) / 0.2) ** 2) * (1 - np.abs(V)) ** 0.8
    spots = (np.sin(U * 40 + V * 7) * np.sin(V * 23 + U * 9) > 0.55).astype(float)
    col = mix((0.85, 0.1, 0.45), f * (0.3 + 0.7 * spots))
    col = mix((0.9, 0.3, 0.6), np.exp(-(V / 0.12) ** 2) * (U > 0.1) * 0.5)
    col = mix((1.0, 0.72, 0.86), 0.3 * U ** 3)
    pos = np.stack([X, Y, Z], -1).reshape(-1, 3)
    idx = []
    for i in range(nu - 1):
        for j in range(nv - 1):
            a = i * nv + j; b = a + 1; c = a + nv; d = c + 1
            idx += [a, c, b, b, c, d]
    return {"pos": np.round(pos, 3).ravel().tolist(),
            "col": np.round(col.reshape(-1, 3), 3).ravel().tolist(), "idx": idx}

HTML = r'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Lilium Orientalis</title>
<style>
html,body{margin:0;height:100%;background:#000;overflow:hidden;font-family:ui-monospace,Menlo,monospace;color:#cfc}
canvas{display:block;touch-action:none}
.l{position:fixed;left:16px;font-size:11px;letter-spacing:.18em;opacity:.8}
#t{top:calc(14px + env(safe-area-inset-top,0px))}
#s{bottom:calc(16px + env(safe-area-inset-bottom,0px))}
button{position:fixed;right:16px;bottom:calc(12px + env(safe-area-inset-bottom,0px));background:none;color:#cfc;border:1px solid #4a6;border-radius:14px;padding:5px 12px;font:inherit;font-size:11px}
</style></head><body>
<div class="l" id="t">LILIUM ORIENTALIS</div><div class="l" id="s"></div><button id="r">REPLAY</button>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
const P=__PETAL__;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ease=x=>x*x*(3-2*x),lerp=(a,b,t)=>a+(b-a)*t;
const scene=new THREE.Scene(),cam=new THREE.PerspectiveCamera(40,1,.1,100);
const ren=new THREE.WebGLRenderer({antialias:true});ren.setPixelRatio(Math.min(devicePixelRatio,2));
document.body.appendChild(ren.domElement);
function size(){const w=innerWidth,h=innerHeight;ren.setSize(w,h);cam.aspect=w/h;
 cam.position.set(0,3.4,11*Math.max(1,.75/(w/h)));cam.lookAt(0,3.2,0);cam.updateProjectionMatrix()}
addEventListener('resize',size);size();
scene.add(new THREE.AmbientLight(0xffffff,.6));
const dl=new THREE.DirectionalLight(0xffffff,1);dl.position.set(3,6,5);scene.add(dl);
const pl=new THREE.PointLight(0xff88bb,.9,20);pl.position.set(-3,4,3);scene.add(pl);
const root=new THREE.Group();scene.add(root);
const green=new THREE.MeshStandardMaterial({color:0x2f9e3a,roughness:.5,side:THREE.DoubleSide});
// ---- stem
const curve=new THREE.CatmullRomCurve3([[0,0,0],[.1,2,.05],[-.05,4,-.05],[.05,6.2,0]].map(p=>new THREE.Vector3(...p)));
const TS=90,RS=8,stemGeo=new THREE.TubeGeometry(curve,TS,.055,RS,false);
root.add(new THREE.Mesh(stemGeo,green));
// ---- petal geometry
const petalGeo=new THREE.BufferGeometry();
petalGeo.setAttribute('position',new THREE.Float32BufferAttribute(P.pos,3));
petalGeo.setAttribute('color',new THREE.Float32BufferAttribute(P.col,3));
petalGeo.setIndex(P.idx);petalGeo.computeVertexNormals();
// ---- leaves
const leaves=[];
for(let i=0;i<14;i++){const f=.06+i*.058,m=new THREE.Mesh(petalGeo,green);
 const piv=new THREE.Group(),tilt=new THREE.Group();piv.position.copy(curve.getPoint(f));
 piv.rotation.y=i*2.4;tilt.rotation.z=-(1.1+.25*Math.sin(i));m.scale.set(1,1.2-f*.5,.55);
 tilt.add(m);piv.add(tilt);root.add(piv);leaves.push({piv,f})}
// ---- flowers
const flowers=[];
function mk(dirv,f,L,bud,delay,sz){
 const g=new THREE.Group(),dir=new THREE.Vector3(...dirv).normalize();
 g.position.copy(curve.getPoint(f));g.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),dir);
 g.add(new THREE.Mesh(new THREE.CylinderGeometry(.03,.045,L,6).translate(0,L/2,0),green));
 const head=new THREE.Group();head.position.y=L;g.add(head);
 const o={g,head,bud,delay,sz,pet:[],solid:null,wire:null,sta:null};
 if(bud){const m=new THREE.Mesh(new THREE.SphereGeometry(1,16,12).scale(.2,.6,.2).translate(0,.55,0),
  new THREE.MeshStandardMaterial({color:0xbddf94,emissive:0x331122,roughness:.5}));head.add(m)}
 else{
  o.solid=new THREE.MeshStandardMaterial({vertexColors:true,side:THREE.DoubleSide,roughness:.55,transparent:true,opacity:0,emissive:0x1a0010});
  o.wire=new THREE.MeshBasicMaterial({color:0xff9ad0,wireframe:true,transparent:true,opacity:0});
  for(let i=0;i<6;i++){const az=new THREE.Group(),tl=new THREE.Group();az.rotation.y=i*Math.PI/3;
   tl.add(new THREE.Mesh(petalGeo,o.solid),new THREE.Mesh(petalGeo,o.wire));az.add(tl);head.add(az);
   o.pet.push({tl,max:(i%2?1.05:1.3)})}
  const sta=new THREE.Group(),am=new THREE.MeshStandardMaterial({color:0xd8481c}),fm=new THREE.MeshStandardMaterial({color:0xf2e6d0});
  for(let i=0;i<6;i++){const a=i*Math.PI/3+.5,e=new THREE.Vector3(Math.cos(a)*.45,1.0,Math.sin(a)*.45);
   const c=new THREE.QuadraticBezierCurve3(new THREE.Vector3(),new THREE.Vector3(0,.6,0),e);
   sta.add(new THREE.Mesh(new THREE.TubeGeometry(c,10,.012,5),fm));
   const an=new THREE.Mesh(new THREE.SphereGeometry(.05,8,6).scale(1,2.2,1),am);an.position.copy(e);an.rotation.z=-Math.cos(a)*.6;sta.add(an)}
  const pc=new THREE.QuadraticBezierCurve3(new THREE.Vector3(),new THREE.Vector3(0,.7,0),new THREE.Vector3(.1,1.25,0));
  sta.add(new THREE.Mesh(new THREE.TubeGeometry(pc,10,.016,5),new THREE.MeshStandardMaterial({color:0xbfe39a})));
  const st=new THREE.Mesh(new THREE.SphereGeometry(.06,8,8),new THREE.MeshStandardMaterial({color:0xff5c9a}));st.position.set(.1,1.25,0);sta.add(st);
  head.add(sta);o.sta=sta}
 root.add(g);flowers.push(o)}
mk([.15,1,.1],.97,.3,false,3.2,1.15);
mk([.7,.7,.4],.8,.9,false,3.7,1.0);
mk([-.8,.65,.35],.68,1.0,false,4.2,.95);
mk([.3,1,-.2],1.0,.2,true,3.4,1);
mk([.6,.9,-.3],.88,.5,true,3.9,.8);
// ---- particles
const N=150,pp=new Float32Array(N*3),home=[];
for(let i=0;i<N;i++)home.push([(Math.random()-.5)*6,Math.random()*7.5,(Math.random()-.5)*4]);
const pg=new THREE.BufferGeometry();pg.setAttribute('position',new THREE.BufferAttribute(pp,3));
root.add(new THREE.Points(pg,new THREE.PointsMaterial({color:0xffffff,size:.07,transparent:true,opacity:.9})));
// ---- loop
let t0=performance.now(),drag=0,down=false,lx=0,rot=0;
r.onclick=()=>t0=performance.now();
ren.domElement.onpointerdown=e=>{down=true;lx=e.clientX};
addEventListener('pointerup',()=>down=false);
addEventListener('pointermove',e=>{if(down){rot+=(e.clientX-lx)*.01;lx=e.clientX}});
const stages=[[0,'STAGE 01 — SEED PARTICLES'],[1.2,'STAGE 02 — STEM & LEAF GROWTH'],[3.4,'STAGE 03 — WIREFRAME BLUEPRINT'],[6,'STAGE 04 — BLOOM COMPLETE']];
let last=performance.now();
function loop(now){requestAnimationFrame(loop);const t=(now-t0)/1000,dt=(now-last)/1000;last=now;
 if(!down)rot+=dt*.18;root.rotation.y=rot;
 s.textContent=stages.filter(x=>t>=x[0]).pop()[1];
 const sp=ease(cl((t-.8)/3.2));stemGeo.setDrawRange(0,Math.floor(sp*TS)*RS*6);
 leaves.forEach(l=>l.piv.scale.setScalar(Math.max(1e-4,ease(cl((sp-l.f)/.3)))));
 flowers.forEach(o=>{const k=t-o.delay;o.g.scale.setScalar(Math.max(1e-4,ease(cl(k/1.2))));
  if(o.bud){o.head.scale.setScalar(lerp(.6,1,ease(cl((k-1)/4)))*o.sz);return}
  const so=ease(cl((k-2.2)/2.2)),wo=cl((k-.6)/1),b=ease(cl((k-2.6)/4.5));
  o.solid.opacity=so;o.wire.opacity=wo*(1-so)*.9;
  o.pet.forEach(p=>{p.tl.rotation.z=-lerp(.12,p.max,b);p.tl.scale.setScalar(lerp(.55,1,b)*o.sz)});
  o.sta.scale.setScalar(Math.max(1e-4,ease(cl((k-4)/2.5)))*o.sz)});
 for(let i=0;i<N;i++){const h=home[i];let x=h[0],y=h[1],z=h[2];
  if(i<80){const c=ease(cl((t-.2-i*.012)/2.2));x=lerp(x,0,c);z=lerp(z,0,c);y=lerp(y,Math.min(h[1],6*sp+.3),c)}
  else{x+=Math.sin(t*.6+i)*.25;y+=Math.sin(t*.4+i*2)*.3;z+=Math.cos(t*.5+i)*.25}
  pp[i*3]=x;pp[i*3+1]=y;pp[i*3+2]=z}
 pg.attributes.position.needsUpdate=true;ren.render(scene,cam)}
requestAnimationFrame(loop);
</script></body></html>'''

if __name__ == "__main__":
    html = HTML.replace("__PETAL__", json.dumps(petal_mesh(), separators=(",", ":")))
    open("lily.html", "w", encoding="utf-8").write(html)
    print("lily.html তৈরি হয়েছে —", len(html) // 1024, "KB")
