// Tramway T1 : une rame par sens, qui roule sur les voies relevées, marque l'arrêt « Gare Centre » et laisse passer le visiteur.
import * as T from 'three';
import {toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
const VMAX=9.5,ACC=1.05,FREIN=1.15,QUAI=22,PAUSE=16,LARG=1.24;
class Voie{ // polyligne paramétrée par la longueur
 constructor(v){this.p=v.p;this.n=v.p.length/3;this.s=[0];for(let i=1;i<this.n;i++)this.s.push(this.s[i-1]+Math.hypot(v.p[i*3]-v.p[i*3-3],v.p[i*3+2]-v.p[i*3-1]));this.L=this.s[this.n-1];this.arret=v.arret;this.k=1}
 a(s,o){while(this.k<this.n-1&&this.s[this.k]<s)this.k++;while(this.k>1&&this.s[this.k-1]>s)this.k--;const i=this.k,t=(s-this.s[i-1])/(this.s[i]-this.s[i-1]||1),p=this.p,a=i*3-3,b=i*3;return o.set(p[a]+(p[b]-p[a])*t,p[a+1]+(p[b+1]-p[a+1])*t,p[a+2]+(p[b+2]-p[a+2])*t)}
}
export async function tram({d,nuit,U,pied,cap,pont}){
 const j=await fetch(d+'tram.json').then(r=>r.ok?r.json():Promise.reject(new Error('tram.json')));const b=await fetch(d+'tram.bin').then(r=>r.arrayBuffer()),G=new T.Group();
 const geo=([o,n])=>{let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(b,o,n*3),3));g.setAttribute('color',new T.BufferAttribute(new Uint8Array(b,o+n*12,n*3),3,true));g=toCreasedNormals(g,.62);g.computeBoundingSphere();return g};
 const corps=new T.MeshStandardMaterial({vertexColors:true,roughness:.32,metalness:.0,envMapIntensity:.9}),vitre=new T.MeshStandardMaterial({vertexColors:true,roughness:.07,metalness:.0,envMapIntensity:1.5}),feux=new T.MeshBasicMaterial({vertexColors:true});
 // le pantographe se replie en approchant du pont de l'avenue Saint-Ruf, comme la caténaire (esplanade.py : 1,75 m sur 22 m)
 if(pont)corps.onBeforeCompile=s=>{s.uniforms.uPont={value:new T.Vector4(pont[0].x,pont[0].z,pont[1].x,pont[1].z)};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec4 uPont;').replace('#include <begin_vertex>','#include <begin_vertex>\nif(position.y>3.5){vec2 w=(modelMatrix*vec4(position,1.)).xz,a=uPont.xy,b=uPont.zw-a;float r=max(0.,1.-max(0.,distance(w,a+b*clamp(dot(w-a,b)/dot(b,b),0.,1.))-5.5)/22.);transformed.y=3.36+(position.y-3.36)*(2.13-1.75*r)/2.13;}')};
 nuit(corps,'tr');// éclairage intérieur, la nuit : plafonnier, dossiers et montants en silhouette ; la cabine reste sombre
 vitre.onBeforeCompile=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vTr;').replace('#include <begin_vertex>','#include <begin_vertex>\nvTr=position;');s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vTr;')};
 nuit(vitre,'tv',`{float h=vTr.y,x=vTr.x,ca=step(.0155,vColor.r),b=mix(.16,.62,smoothstep(.75,1.75,h))+.9*smoothstep(.09,.0,abs(h-2.2));vec2 q=abs(vec2((fract(x*1.22)-.5)/1.22,h-.88))-vec2(.17,.40);float sd=length(max(q,0.))+min(max(q.x,q.y),0.)-.07;b*=1.-.66*smoothstep(.012,-.012,sd);b*=1.-.5*step(fract(x*.41+.2),.035);outgoingLight+=mix(vec3(.05,.06,.07),vec3(.92,.84,.66)*b*.62,ca)*uNuit;}`);
 // ombre de contact : la carte d'ombre de la ville ne suit pas les objets mobiles
 const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),im=x.createImageData(64,64);for(let i=0;i<4096;i++){const u=Math.abs(i%64-31.5)/31.5,v=Math.abs((i>>6)-31.5)/31.5,f=(e,a)=>1-Math.min(1,Math.max(0,(e-a)/(1-a)));im.data[i*4+3]=175*f(u,.86)*f(v,.45)**1.5}x.putImageData(im,0,0);
 const om=new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),og=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2);
 const gs=j.caisses.map(q=>[geo(q.corps),q.vitre[1]?geo(q.vitre):null,q.feux[1]?geo(q.feux):null]),LT=j.caisses.reduce((a,q)=>a+q.L,0)+j.jeu*(j.caisses.length-1);
 // girouette : ligne et terminus
 const gir=n=>{const c=document.createElement('canvas');c.width=512;c.height=80;const x=c.getContext('2d');x.fillStyle='#060606';x.fillRect(0,0,512,80);x.fillStyle='#ffb347';x.font='600 52px system-ui,sans-serif';x.textBaseline='middle';x.fillText('T1',18,43);x.fillText(n,112,43,384);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return new T.MeshBasicMaterial({map:t})},gg=new T.PlaneGeometry(1.02,.16).rotateX(-.63).rotateY(Math.PI/2);
 if(j.verres){const n=j.verres.length/12,g=new T.BufferGeometry(),I=[];for(let i=0;i<n;i++)I.push(i*4,i*4+1,i*4+2,i*4,i*4+2,i*4+3);g.setAttribute('position',new T.BufferAttribute(new Float32Array(j.verres),3));g.setIndex(I);g.computeVertexNormals();const m=new T.MeshStandardMaterial({color:0x9db0b2,roughness:.05,transparent:true,opacity:.2,depthWrite:false,side:T.DoubleSide,envMapIntensity:1.4});G.add(new T.Mesh(g,m))}
 const A=new T.Vector3(),B=new T.Vector3(),D=new T.Vector3(),R=[];
 j.voies.forEach((v,i)=>{const V=new Voie(v),r={V,s:0,v:0,e:'quai',t:i?0:12,g:[]};r.s=V.arret-LT;j.caisses.forEach((q,k)=>{const g=new T.Group();g.add(new T.Mesh(gs[k][0],corps));if(gs[k][1])g.add(new T.Mesh(gs[k][1],vitre));if(gs[k][2])g.add(new T.Mesh(gs[k][2],feux));const o=new T.Mesh(og,om);o.scale.set(q.L+1.2,1,3.6);o.position.set(q.L/2,.035,0);o.renderOrder=1;g.add(o);if(k===j.caisses.length-1){const t=new T.Mesh(gg,gir(i?'Saint-Roch':'Saint-Chamand'));t.position.set(q.L-2.15+1.40,2.24,0);g.add(t)}G.add(g);r.g.push(g)});if(i){r.s=4;r.e='roule';r.v=VMAX}R.push(r)});
 function pose(r){let s=r.s;r.g.forEach((g,k)=>{const L=j.caisses[k].L;r.V.a(s,A);r.V.a(s+L,B);D.subVectors(B,A);g.position.copy(A);g.rotation.set(0,Math.atan2(-D.z,D.x),Math.atan2(D.y,Math.hypot(D.x,D.z)),'YZX');s+=L+j.jeu})}
 // quelqu'un sur la voie devant la rame : distance libre
 function libre(r){const t=r.s+LT,l=r.v*r.v/(2*FREIN)+7;for(let e=.6;e<l;e+=1.2){if(t+e>r.V.L)break;r.V.a(t+e,A);if(Math.hypot(A.x-pied.x,A.z-pied.z)<1.75&&Math.abs(A.y-pied.y)<3)return e}return 1e9}
 function avance(r,dt){
  if(r.e==='quai'){r.v=0;r.t+=dt;if(r.t>QUAI&&libre(r)>6)r.e='part'}
  else if(r.e==='pause'){r.t+=dt;if(r.t>PAUSE){r.s=2;r.v=VMAX*.8;r.e='roule'}}
  else{const reste=r.e==='roule'?r.V.arret-LT-r.s:1e9,o=libre(r)-2.6,m=Math.min(reste,Math.max(0,o)),but=Math.min(VMAX,Math.sqrt(2*FREIN*.92*Math.max(0,m)));r.v+=T.MathUtils.clamp(but-r.v,-3.2*dt,ACC*dt);if(r.v<.12&&m>.05&&m<1e8)r.v=Math.min(.12,m);r.s+=Math.max(0,r.v)*dt;
   if(r.e==='roule'&&reste<.06){r.e='quai';r.t=0}if(r.s+LT>r.V.L-2){r.e='pause';r.t=0}}
  const vu=r.e!=='pause';r.g.forEach(g=>g.visible=vu);if(vu)pose(r)}
 function repousse(){ // le visiteur contourne la rame
  for(const r of R){if(r.e==='pause')continue;r.g.forEach((g,k)=>{const L=j.caisses[k].L,dx=pied.x-g.position.x,dz=pied.z-g.position.z;if(dx*dx+dz*dz>400||Math.abs(pied.y-g.position.y)>3.2)return;const a=g.rotation.y,ca=Math.cos(a),sa=Math.sin(a),u=dx*ca-dz*sa,w=dx*sa+dz*ca,m=cap.r+LARG,n=L+cap.r+(k===r.g.length-1?.1:0);if(u<-cap.r||u>n||Math.abs(w)>=m)return;
   const f=(k===r.g.length-1&&n-u<m-Math.abs(w))?[n-u,0]:(k===0&&u+cap.r<m-Math.abs(w))?[-u-cap.r,0]:[0,(w<0?-1:1)*(m-Math.abs(w))];pied.x+=f[0]*ca+f[1]*sa;pied.z+=-f[0]*sa+f[1]*ca})}}
 R.forEach(r=>avance(r,0));
 return{G,R,LT,suit(dt,vol){for(const r of R)avance(r,dt);if(!vol)repousse()}}}
