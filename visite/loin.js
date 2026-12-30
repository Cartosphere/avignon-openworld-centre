// Ville hors secteurs, Rhône réfléchissant et relief jusqu'au Ventoux
import * as T from 'three';import {Q} from './qualite.js';import {tuiles} from './tuiles.js';
const TYPES={i2:Int16Array,u1:Uint8Array,i4:Int32Array};
async function lire(base,nom='ville'){
 const [m,b]=await Promise.all([fetch(base+nom+'.json').then(r=>r.json()),fetch(base+nom+'.bin').then(r=>new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer())]);const u=new Uint8Array(b),o={meta:m};
 for(const k in m){const e=m[k];if(!e.t)continue;const A=TYPES[e.t],w=A.BYTES_PER_ELEMENT,N=e.n*e.c,r=new Uint8Array(N*w);for(let j=0;j<w;j++)for(let i=0,p=e.o+j*N;i<N;i++)r[i*w+j]=u[p+i];const a=new A(r.buffer),f=new A(N);for(let c=0;c<e.c;c++){let s=0;for(let i=0;i<e.n;i++){s=e.d?s+a[c*e.n+i]:a[c*e.n+i];f[i*e.c+c]=s;s=f[i*e.c+c]}}o[k]=f}
 return o}
const s8={value:null},s2={value:null},s100={value:null};let ms,mb;const _a=new T.Vector3();
const tx=async(base,n)=>{const t=await new T.TextureLoader().loadAsync(base+n);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
function outils([CX,CY],R,G){const cg=Math.cos(R.g),sg=Math.sin(R.g),k=R.k;
 const mat=(sx,sy,sz)=>new T.Matrix4().set(cg*k*sx,sg*k*sy,0,(CX*cg+CY*sg)*k, 0,0,sz,-R.alt, sg*k*sx,-cg*k*sy,0,(CX*sg-CY*cg)*k, 0,0,0,1);
 const maille=(g,m,M4,nom)=>{const o=new T.Mesh(g,m);o.matrixAutoUpdate=false;o.matrix.copy(M4);o.name=nom;o.receiveShadow=true;G.add(o);return o};
 const geo=(p,i,c=3)=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,c));g.setIndex(new T.BufferAttribute(new Uint32Array(i.buffer),1));return g};
 return{mat,maille,geo,cg,sg,k,CX,CY}}
function matieres(U,BRUIT,nuit){if(ms)return;
 ms=new T.MeshStandardMaterial({roughness:1});ms.onBeforeCompile=s=>{s.uniforms.a=s8;s.uniforms.b=s2;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vL;').replace('#include <begin_vertex>','#include <begin_vertex>\nvL=position.xy/8.;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vL;uniform sampler2D a,b;'+BRUIT).replace('#include <color_fragment>',`{vec3 c=texture2D(a,vL/8000.+.5).rgb;vec2 q=vL/2600.+.5;float m=smoothstep(.5,.47,max(abs(q.x-.5),abs(q.y-.5)));c=mix(c,texture2D(b,q).rgb,m);
  float ve=smoothstep(.0,.05,c.g-max(c.r,c.b)*.98);c=pow(c,vec3(.98))*.86+.012;c*=mix(vec3(1.02,1.,.92),vec3(1.02,1.02,.70),ve);c*=.88+.24*fbm(vL*.6)+.1*(vn(vL*3.)-.5);diffuseColor.rgb=c;}`)};nuit(ms,'loin_sol');
 mb=new T.MeshStandardMaterial({roughness:.86,flatShading:true});mb.onBeforeCompile=s=>{s.uniforms.uNuit=U.nuit;s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,0.,1.);').replace('#include <common>','#include <common>\nattribute vec4 coul;attribute vec2 fen;varying vec4 vC;varying vec3 vF;varying vec3 vB;').replace('#include <begin_vertex>','vec3 transformed=position.xyz;\nvC=coul;vF=vec3(haut/32.,fen.x/4.,fen.y);vB=(modelMatrix*vec4(position.xyz,1.)).xyz;').replace('#include <common>','#include <common>\nattribute float haut;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec4 vC;varying vec3 vF;varying vec3 vB;uniform float uNuit;'+BRUIT).replace('#include <color_fragment>',`{vec3 c=pow(vC.rgb,vec3(2.2));if(vC.a<.4&&vC.r-vC.b>.06)c=mix(c,vec3(dot(c,vec3(.33)))*vec3(1.12,1.,.86),.26)*vec3(.94,.98,1.);float dC=length(vB-cameraPosition);
  if(vC.a>.4){float hz=fract(vC.a*255.*.37);float H=vF.y,h=vF.x;c*=.86+.22*fbm(vec2(vB.x+vB.z,vB.y*.4)*.5);c*=mix(.72,1.,smoothstep(-.3,2.2,h));
   if(H>2.4){float ne=max(1.,floor(H/3.15+.2)),he=H/ne,fl=floor(h/he),fy=fract(h/he)*he,ux=vF.z,fx=(fract(ux)-.5)*2.9;float w=fwidth(ux)*2.9+.02,wy=fwidth(h)+.02;
    float rdc=step(fl,.5),b0=mix(.95,.1,rdc*step(.55,h21(vec2(floor(ux),hz)))),b1=min(he-.45,b0+1.75);float lx=.52,ok=step(-.01,fl)*step(fl,ne-.5);
    float v=smoothstep(lx+w,lx-w*.2,abs(fx))*smoothstep(b0-wy,b0+wy*.2,fy)*smoothstep(b1+wy,b1-wy*.2,fy)*ok;float av=smoothstep(1.5,4.5,max(w,wy)*2.);v=mix(v,.16,av);
    float sv=smoothstep(lx*2.+w,lx*2.-w*.2,abs(fx))*smoothstep(b0-wy,b0+wy*.2,fy)*smoothstep(b1+wy,b1-wy*.2,fy)*ok*step(.35,hz)*(1.-rdc);sv=mix(sv,.14*step(.35,hz),av);
    vec3 vo=hz<.5?vec3(.24,.30,.30):hz<.7?vec3(.30,.35,.40):hz<.85?vec3(.20,.13,.08):vec3(.42,.40,.35);c=mix(c,vo,sv*.8);c=mix(c,vec3(.035,.045,.055),v);
    float li=step(.66,h21(vec2(floor(ux)+hz*91.,fl+floor(vB.x*.02)*7.)))*uNuit;totalEmissiveRadiance+=mix(vec3(1.,.62,.28),vec3(1.,.8,.55),h21(vec2(fl,floor(ux))))*v*mix(li,.33*uNuit,av)*1.1;}
   totalEmissiveRadiance+=c*vec3(1.,.60,.28)*uNuit*.34*exp(-max(h,0.)*.22);}
  else{vec3 nf=normalize(cross(dFdx(vB),dFdy(vB)));float pe=1.-abs(nf.y);vec2 dr=normalize(nf.xz+1e-4);float ro=smoothstep(.03,.1,c.r-c.b),a=dot(vB.xz,vec2(-dr.y,dr.x)),e=vB.y/max(.2,sqrt(1.-nf.y*nf.y)+.01);
   c*=.80+.36*fbm(vB.xz*.35)+.12*(h21(floor(vec2(a*2.2,e*2.)))-.5);c*=mix(1.,.80+.34*(.5+.5*cos(a*25.)),ro*step(.02,pe)*(1.-smoothstep(70.,190.,dC)));}
  diffuseColor.rgb=c;}`)};nuit(mb,'loin_bat');
}
/** volumes simples sous les secteurs détaillés : un sol et un pâté de maisons par dalle, retirés quand la dalle arrive */
export async function relais(base,{R,U,BRUIT,nuit}){const [d,a]=await Promise.all([lire(base,'relais'),tx(base,'sol2_l.jpg')]);s2.value??=a;s8.value??=a;const G=new T.Group(),{mat,maille,geo}=outils(d.meta.c,R,G);matieres(U,BRUIT,nuit);const MB=mat(1/8,1/8,1/32),D=new Map(),gs=geo(d.sol_p,d.sol_i);gs.computeVertexNormals();
 const gb=batiments(d),part=(g,a,n)=>{const h=new T.BufferGeometry();for(const k in g.attributes)h.setAttribute(k,g.attributes[k]);h.setIndex(g.index);h.setDrawRange(a*3,n*3);const b=h.boundingBox=new T.Box3(),v=new T.Vector3(),p=g.attributes.position,x=g.index.array;for(let i=a*3;i<(a+n)*3;i++)b.expandByPoint(v.set(p.getX(x[i]),p.getY(x[i]),p.getZ(x[i])));h.boundingSphere=b.getBoundingSphere(new T.Sphere());return h};
 const ge=geo(d.eau_p,d.eau_i),me=matEau(U,BRUIT,nuit);for(const[n,a,b,c,e,f,h]of d.meta.cel){const l=[];if(b)l.push(maille(part(gb,a,b),mb,MB,'relais'));l.push(maille(part(gs,c,e),ms,MB,'relais'));if(h)l.push(maille(part(ge,f,h),me,MB,'eau'));l.forEach((o,i)=>o.castShadow=!!b&&!i);D.set(n,l)}return{G,D}}
function batiments(d){const P=d.bat_p,g=new T.BufferGeometry(),ab=new T.InterleavedBuffer(P,4);g.setAttribute('position',new T.InterleavedBufferAttribute(ab,3,0));g.setAttribute('haut',new T.InterleavedBufferAttribute(ab,1,3));g.setAttribute('coul',new T.BufferAttribute(d.bat_c,4,true));g.setAttribute('fen',new T.BufferAttribute(d.bat_w,2));g.setIndex(new T.BufferAttribute(new Uint32Array(d.bat_i.buffer),1));return g}
export async function ville(base,{R,U,BRUIT,nuit}){
 const l=Q.tex<1?'_l':'',[d,a8,a2,a100]=await Promise.all([lire(base),tx(base,`sol8${l}.jpg`),l?null:tx(base,'sol2.jpg'),tx(base,`sol100${l}.jpg`)]);s8.value=a8;s100.value=a100;if(a2){s2.value?.dispose();s2.value=a2}
 const G=new T.Group(),{mat,maille,geo,cg,sg,k,CX,CY}=outils(d.meta.c,R,G);matieres(U,BRUIT,nuit);
 const PAV=[];
 // --- sol : ortho IGN, reprise près des secteurs
 const gs=geo(d.sol_p,d.sol_i);gs.computeVertexNormals();for(const h of tuiles(gs,8000,0,1))PAV.push(maille(h,ms,mat(1/8,1/8,1/32),'loin_sol'));
 const mf=new T.MeshStandardMaterial({roughness:1});mf.onBeforeCompile=s=>{s.uniforms.a=s100;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec2 vL;').replace('#include <begin_vertex>','#include <begin_vertex>\nvL=position.xy/.6;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec2 vL;uniform sampler2D a;').replace('#include <color_fragment>','{vec3 c=texture2D(a,vL/104000.+.5).rgb;diffuseColor.rgb=pow(c,vec3(1.15))*vec3(1.,1.02,.92);}')};nuit(mf,'loin_relief');
 const gf=geo(d.far_p,d.far_i);gf.computeVertexNormals();for(const h of tuiles(gf,6000,0,1))maille(h,mf,mat(1/.6,1/.6,1/8),'loin_relief');
 // --- bâtiments : fenêtres et tuiles dessinées par le shader
 {const MB=mat(1/8,1/8,1/32),v=new T.Vector3();for(const h of tuiles(batiments(d),4000,0,1)){const o=maille(h,mb,MB,'loin_bat');h.boundingBox.getCenter(v);o.castShadow=Math.hypot(v.x,v.y)/8<2600;PAV.push(o)}}
 // --- arbres
 const boule=(det)=>{const g=new T.IcosahedronGeometry(1,det),p=g.attributes.position,N=g.attributes.normal;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),b=1+.17*Math.sin(x*5.1+y*3.3)*Math.cos(z*4.7-y*2.1)+.09*Math.sin(x*9+z*11);N.setXYZ(i,x,y*.8+.35,z);p.setXYZ(i,x*b,y*b,z*b)}return g};
 const ma=new T.MeshStandardMaterial({roughness:1});ma.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vB;varying float vY;').replace('#include <begin_vertex>','#include <begin_vertex>\nvB=(modelMatrix*instanceMatrix*vec4(position,1.)).xyz;vY=position.y;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vB;varying float vY;'+BRUIT).replace('#include <color_fragment>','#include <color_fragment>\n{float dC=length(vB-cameraPosition),f=vn(vB.xz*1.6+vB.y*1.3)*.4+vn(vB.zy*3.7+vB.x)*.3+vn(vB.xy*8.+vB.z*5.)*.3;f=smoothstep(.18,.82,f);diffuseColor.rgb*=mix(1.,.28+1.35*f,1.-smoothstep(300.,1600.,dC))*(.62+.45*smoothstep(-1.,.7,vY));}')};nuit(ma,'loin_arb');
 const A=d.arb,AC=d.arb_c,na=A.length/5,CEL=new Map();const q=new T.Object3D(),c=new T.Color();for(let i=0;i<na;i++){const x=A[i*5]/8,y=A[i*5+1]/8,pr=Math.hypot(x,y)<1500?1:0,k_=pr+'|'+Math.floor((x+4000)/500)+'|'+Math.floor((y+4000)/500);(CEL.get(k_)??CEL.set(k_,[]).get(k_)).push(i)}
 const gA=[boule(0),boule(1),boule(2)],ARB=[];for(const [k_,l] of CEL){const pr=+k_[0],I=new T.InstancedMesh(gA[pr],ma,l.length);I.userData.n=l.length;l.sort((a,b)=>(a*2654435761>>>0)-(b*2654435761>>>0));l.forEach((i,j)=>{const x=A[i*5]/8+CX,y=A[i*5+1]/8+CY,h=A[i*5+3]/100,r=A[i*5+4]/100;q.position.set((x*cg+y*sg)*k,A[i*5+2]/32-R.alt+h*.56,(x*sg-y*cg)*k);q.rotation.y=i*2.4;q.scale.set(r,h*.47,r);q.updateMatrix();I.setMatrixAt(j,q.matrix);const v=.75+.5*((i*7919%97)/97);{const e=(AC[i*3]*.3+AC[i*3+1]*.5+AC[i*3+2]*.2)/255,l=(.045+.32*Math.pow(e,1.6))*v,j_=(i*2654435761>>>0)%101/101;c.setRGB(l*(.60+.30*j_),l*.98,l*(.32+.10*j_))};I.setColorAt(j,c)});I.castShadow=!!pr;I.receiveShadow=true;{const b=I.userData.b=new T.Box3(),M=I.instanceMatrix.array;for(let i=0;i<l.length;i++){const e=i*16,r=M[e]*M[e]+M[e+2]*M[e+2];const w=Math.sqrt(r)*1.3,h=M[e+5]*1.3;b.min.min(_a.set(M[e+12]-w,M[e+13]-h,M[e+14]-w));b.max.max(_a.set(M[e+12]+w,M[e+13]+h,M[e+14]+w))}I.boundingBox=b;I.boundingSphere=b.getBoundingSphere(new T.Sphere())}G.add(I);ARB.push(I)}
 /** forme et nombre des arbres selon la distance */
 const regle=cam=>{for(const I of ARB){const d=I.userData.b.distanceToPoint(cam.position),g=gA[d<Q.arbre[0]?2:d<Q.arbre[1]?1:0];if(I.geometry!==g)I.geometry=g;I.count=Math.ceil(I.userData.n*Math.min(1,Q.arbreMax/Math.max(1,d*1.6)))}};
 // --- eau
 const ge=geo(d.eau_p,d.eau_i);const eau=maille(ge,matEau(U,BRUIT,nuit),mat(1/8,1/8,1/32),'eau');
 const bord=[];for(let i=0;i<d.eau_p.length;i+=3){const x=d.eau_p[i]/8+CX,y=d.eau_p[i+1]/8+CY;if(Math.abs(d.eau_p[i+2]/32-d.meta.zw)<.2)bord.push((x*cg+y*sg)*k,(x*sg-y*cg)*k)}
 return{G,eau,bord,PAV,ARB,regle,niveau:d.meta.zw-R.alt}}
// --- Rhône : rides, réflexion plane, Fresnel
let _me=null;
export function matEau(U,BRUIT,nuit){if(_me)return _me;const m=_me=new T.MeshStandardMaterial({color:0x2c3f3a,roughness:.22,metalness:0,envMapIntensity:.0,side:T.DoubleSide});
 m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uT:U.t,uRef:U.ref,uRM:U.refM,uOn:U.refOn});s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=vec3(0.,1.,0.);').replace('#include <common>','#include <common>\nvarying vec3 vE;varying vec4 vRf;uniform mat4 uRM;').replace('#include <begin_vertex>','#include <begin_vertex>\nvE=(modelMatrix*vec4(position,1.)).xyz;vRf=uRM*vec4(vE,1.);');
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vE;varying vec4 vRf;uniform float uT,uOn;uniform sampler2D uRef;vec3 nE;float FE;'+BRUIT+`
 float onde(vec2 p){return fbm(p*.10+vec2(uT*.05,-uT*.03))*1.5+fbm(p*.55+vec2(-uT*.16,uT*.10))*.42+vn(p*2.6+vec2(uT*.6,-uT*.5))*.05;}`).replace('#include <normal_fragment_maps>',`{float d=length(vE-cameraPosition),e=.3+d*.004;vec2 p=vE.xz;float h=onde(p),k=1./(1.+d*.0045);nE=normalize(vec3(-(onde(p+vec2(e,0.))-h)/e*k,2.4,-(onde(p+vec2(0.,e))-h)/e*k));normal=normalize((viewMatrix*vec4(nE,0.)).xyz);}`)
 .replace('#include <opaque_fragment>',`{vec3 V=normalize(cameraPosition-vE);FE=.02+.98*pow(1.-clamp(dot(V,nE),0.,1.),5.);FE=min(FE,.92);vec2 u=vRf.xy/vRf.w+nE.xz*vec2(.10,.16);vec3 r=texture2D(uRef,clamp(u,.002,.998)).rgb;vec3 ci=pow(fogColor,vec3(1.05))*mix(vec3(.55,.75,1.05),vec3(1.),pow(1.-clamp(reflect(-V,nE).y,0.,1.),3.));outgoingLight=mix(outgoingLight,mix(ci,r,uOn),FE*.95);}
 #include <opaque_fragment>`)};nuit(m,'eau');return m}
// caméra miroir sous le plan d'eau
export class Miroir{constructor(U,niveau){this.U=U;this.n=niveau;this.cam=new T.PerspectiveCamera();this.rt=new T.WebGLRenderTarget(4,4,{type:T.HalfFloatType,samples:0});U.ref.value=this.rt.texture;this.b=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1)}
 taille(w,h){this.rt.setSize(Math.max(4,w*Q.miroir|0),Math.max(4,h*Q.miroir|0))}
 rendre(rd,sc,cam,cache){const y=this.n+.02,c=this.cam,S=new T.Matrix4().set(1,0,0,0,0,-1,0,2*y,0,0,1,0,0,0,0,1);cam.updateMatrixWorld();
  // regard miroir : position et cible symétriques, haut inversé
  const p=new T.Vector3().setFromMatrixPosition(cam.matrixWorld),f=new T.Vector3(0,0,-1).transformDirection(cam.matrixWorld),u=new T.Vector3(0,1,0).transformDirection(cam.matrixWorld);c.position.set(p.x,2*y-p.y,p.z);c.up.set(-u.x,u.y,-u.z).negate();f.y*=-1;c.up.set(u.x,-u.y,u.z);c.lookAt(c.position.clone().add(f));c.projectionMatrix.copy(cam.projectionMatrix);c.near=cam.near;c.far=cam.far;c.updateMatrixWorld();c.matrixWorldInverse.copy(c.matrixWorld).invert();
  this.U.refM.value.copy(this.b).multiply(c.projectionMatrix).multiply(c.matrixWorldInverse);
  const pl=new T.Plane(new T.Vector3(0,1,0),-y).applyMatrix4(c.matrixWorldInverse),q=new T.Vector4(pl.normal.x,pl.normal.y,pl.normal.z,pl.constant),P=c.projectionMatrix,e=P.elements,v=new T.Vector4((Math.sign(q.x)+e[8])/e[0],(Math.sign(q.y)+e[9])/e[5],-1,(1+e[10])/e[14]);q.multiplyScalar(2/q.dot(v));e[2]=q.x;e[6]=q.y;e[10]=q.z+1;e[14]=q.w;c.projectionMatrixInverse.copy(P).invert();
  const vis=cache.filter(o=>o.visible);for(const o of vis)o.visible=false;const t=rd.getRenderTarget(),tm=rd.toneMapping;rd.toneMapping=T.NoToneMapping;rd.setRenderTarget(this.rt);rd.clear();rd.render(sc,c);rd.setRenderTarget(t);rd.toneMapping=tm;for(const o of vis)o.visible=true}}
