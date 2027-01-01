// Carrefours : feux tricolores et leur cycle, stops, cédez-le-passage, lignes au sol. Emplacements et sens : OpenStreetMap ; durées supposées.
import * as T from 'three';
import {allume} from './quai.js';
const JAUNE=3,TEINTES={r:[2.6,.16,.10],o:[2.6,1.05,.10],v:[.18,2.1,.95]},ETEINT={r:[.05,.010,.008],o:[.05,.026,.006],v:[.008,.035,.022]},ORD=['r','o','v'];
export async function carrefours({d,M,local,sonde,cam,U,nuit}){
 const J=await fetch(d+'signaux.json').then(r=>r.ok?r.json():Promise.reject(new Error('signaux.json'))),G=new T.Group(),O=M(0,0,0);G.name='carrefours';
 // n : vecteur vers la droite du conducteur
 const S=J.s.map(([k,x,y,ux,uy,h,un,g,f])=>{const p=M(x,y,0),e=M(ux,uy,0).sub(O).normalize();return{k,x:p.x,z:p.z,dx:e.x,dz:e.z,h,un:!!un,g,f,pose:false,vis:null}}),NF=S.filter(s=>s.k===0&&s.g>=0).length,NS=S.filter(s=>s.k===1).length,NC=S.filter(s=>s.k===2).length;
 /** couleur d'un feu et secondes restantes avant qu'elle change */
 function etat(s,t=U.t.value){if(s.g<0){const q=-1-s.g,c=u=>allume('v',q,u)?'v':allume('o',q,u)?'o':'r',a=c(t);let r=0;while(r<64&&c(t+r)===a)r+=.5;return{c:a,r}}
  const[cy,de,ph]=J.c[s.g],u=(t+de)%cy,[a,l]=ph[s.f];if(u>=a&&u<a+l)return{c:'v',r:a+l-u};if(u>=a+l&&u<a+l+JAUNE)return{c:'o',r:a+l+JAUNE-u};return{c:'r',r:((a-u)%cy+cy)%cy}}
 // ---------- modèles
 const std=(c,r,m=0)=>{const x=new T.MeshStandardMaterial({color:c,roughness:r,metalness:m});nuit(x,'tr');return x},ins=(g,m,n)=>{const I=new T.InstancedMesh(g,m,Math.max(1,n));I.count=0;I.frustumCulled=false;I.receiveShadow=true;G.add(I);return I};
 const mat=new T.CylinderGeometry(.045,.055,3.35,12);mat.translate(0,1.675,0);const pot=new T.CylinderGeometry(.03,.03,2.75,10);pot.translate(0,1.375,0);
 const coffre=()=>{const L=[],b=(w,h,p,y,z)=>{const g=new T.BoxGeometry(w,h,p);g.translate(0,y,z);L.push(g)};b(.30,.94,.17,2.80,.13);b(.115,.35,.09,1.52,.09);for(const y of[3.09,2.80,2.51]){const g=new T.CylinderGeometry(.118,.118,.16,20,1,true,0,Math.PI);g.rotateX(Math.PI/2);g.rotateZ(Math.PI/2);g.translate(0,y,.29);L.push(g)}
  const n=L.reduce((a,g)=>a+g.index.count,0),P=[],N=[];for(const g of L){const q=g.toNonIndexed();P.push(...q.attributes.position.array);N.push(...q.attributes.normal.array)}const r=new T.BufferGeometry();r.setAttribute('position',new T.Float32BufferAttribute(P,3));r.setAttribute('normal',new T.Float32BufferAttribute(N,3));return r};
 const mN=std(0x15171a,.55);mN.side=T.DoubleSide;const I={mat:ins(mat,std(0x3b1c1b,.5,.2),NF),cof:ins(coffre(),mN,NF),pot:ins(pot,std(0x9a9ea1,.4,.7),NS+NC)};
 const image=(f)=>{const c=document.createElement('canvas');c.width=c.height=256;const x=c.getContext('2d');f(x);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=4;return t},poly=(x,n,r,a0,cx=128,cy=128)=>{x.beginPath();for(let i=0;i<n;i++){const a=a0+i*2*Math.PI/n;x.lineTo(cx+r*Math.cos(a),cy+r*Math.sin(a))}x.closePath()};
 const pan=(f,n)=>{const m=new T.MeshStandardMaterial({map:image(f),alphaTest:.5,roughness:.45,side:T.DoubleSide});m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','#include <map_fragment>\nif(!gl_FrontFacing)diffuseColor.rgb=vec3(.36,.37,.38);')};nuit(m,'tr');const g=new T.PlaneGeometry(.84,.84);g.translate(0,2.42,.045);return ins(g,m,n)};
 I.stop=pan(x=>{poly(x,8,126,Math.PI/8);x.fillStyle='#f4f2ee';x.fill();poly(x,8,117,Math.PI/8);x.fillStyle='#b9141b';x.fill();x.fillStyle='#f7f5f1';x.font='700 84px "Segoe UI",system-ui,sans-serif';x.textAlign='center';x.textBaseline='middle';x.fillText('STOP',128,133,196)},NS);
 I.ced=pan(x=>{const t=(r,c)=>{x.lineJoin='round';poly(x,3,r,Math.PI/2,128,92);x.fillStyle=x.strokeStyle=c;x.lineWidth=18;x.stroke();x.fill()};t(122,'#b9141b');t(76,'#f7f5f1')},NC);
 const lg=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),ml=new T.MeshStandardMaterial({color:0xc9c6bd,roughness:.9,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4});nuit(ml,'tr');I.lig=ins(lg,ml,S.length*14);I.lig.renderOrder=1;
 const len=ins(new T.CircleGeometry(1,20),new T.MeshBasicMaterial({color:0xffffff}),NF*6);
 const c=document.createElement('canvas');c.width=c.height=64;{const x=c.getContext('2d'),g=x.createRadialGradient(32,32,2,32,32,32);g.addColorStop(0,'#ffff');g.addColorStop(.25,'#fff6');g.addColorStop(1,'#fff0');x.fillStyle=g;x.fillRect(0,0,64,64)}
 const hal=ins(new T.PlaneGeometry(2,2),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}),NF);hal.renderOrder=2;hal.receiveShadow=false;
 // ---------- pose : au bord du trottoir, quand le sol est arrivé
 const m4=new T.Matrix4(),q4=new T.Quaternion(),Y=new T.Vector3(0,1,0),A=new T.Vector3(),B=new T.Vector3(),C=new T.Vector3(),E=new T.Vector3(1,1,1),k3=new T.Color(),ray=new T.Ray(),sol=(x,z,y)=>{ray.origin.set(x,y,z);ray.direction.set(0,-1,0);return sonde(ray)?.point.y??null},met=(i,m)=>{i.setMatrixAt(i.count,m);i.instanceMatrix.needsUpdate=true;return i.count++};
 function pose(s){const nx=-s.dz,nz=s.dx,y0=cam.position.y+5,h0=sol(s.x+nx*Math.min(1.2,s.h*.5),s.z+nz*Math.min(1.2,s.h*.5),y0);if(h0===null)return false;
  // mur à droite, puis bordure de trottoir ; dans un évasement, le poteau recule jusqu'à la première bordure
  const cote=u=>{const X=s.x-s.dx*u,Z=s.z-s.dz*u,y=sol(X+nx*Math.min(1.2,s.h*.5),Z+nz*Math.min(1.2,s.h*.5),h0+1.6)??h0;ray.origin.set(X,y+1.3,Z);ray.direction.set(nx,0,nz);const mur=sonde(ray)?.distance??99;let pr=null;for(let e=Math.max(.8,s.h-1.6);e<Math.min(s.h+(s.un?6:3.4),mur-.2);e+=.2){const h=sol(X+nx*e,Z+nz*e,y+1.2);if(h===null)break;if(pr!==null&&h-pr>.05&&h-pr<.35)return{X,Z,y,mur,b:e};pr=h}return{X,Z,y,mur,b:null}};
  const ici=cote(0);let po=ici;for(let u=1.5;po.b===null&&u<9;u+=1.5)po=cote(u);if(po.b===null)po=ici;
  const e=Math.min((po.b??Math.min(s.h,po.mur-.5))+(po.b===null?.45:.5),po.mur-.22),x=po.X+nx*e,z=po.Z+nz*e,y=sol(x,z,po.y+1.2)??po.y,bord=ici.b??po.b??Math.min(s.h,ici.mur-.5);s.pose=true;s.y=h0;
  q4.setFromAxisAngle(Y,Math.atan2(-s.dx,-s.dz));if(s.g>=0||s.k){m4.compose(A.set(x,y,z),q4,E);if(s.k===0){met(I.mat,m4);met(I.cof,m4);s.l=len.count;for(let r=0;r<2;r++)for(let i=0;i<3;i++){const R=r?.034:.098;A.set(x,y+(r?1.62-.10*i:3.09-.29*i),z).addScaledVector(B.set(-s.dx,0,-s.dz),r?.139:.219);m4.compose(A,q4,C.setScalar(R));met(len,m4);if(!r){s.H??=[];s.H.push(m4.clone().compose(A.addScaledVector(B,.12),q4,C.setScalar(.42)))}}s.vis=''}else{met(I.pot,m4);met(s.k===1?I.stop:I.ced,m4)}}
  // ligne au sol, posée sur la pente
  if(s.g<0)return true;const g=s.un?-Math.max(s.h,0)+.15:.12,l=bord-.1-g;if(l<1)return true;const ep=s.k===0?.15:.5,pas=s.k===1?0:1,n=pas?Math.floor(l):1,pt=(t,u,o)=>{const X=s.x+nx*t+s.dx*u,Z=s.z+nz*t+s.dz*u;return o.set(X,sol(X,Z,h0+1.2)??h0,Z)};
  for(let i=0;i<n&&I.lig.count<S.length*14;i++){const a=pas?g+i*(l/n):g,w=pas?.5:l,k=pas?1:Math.max(1,Math.round(l/1.5));for(let j=0;j<k;j++){const t0=a+w*j/k,t1=a+w*(j+1)/k,P=pt(t0,-ep/2,new T.Vector3()),Q=pt(t1,-ep/2,new T.Vector3()),R=pt(t0,ep/2,new T.Vector3());if(Math.abs(P.y-Q.y)>.12||Math.abs(P.y-R.y)>.12)continue;const X=Q.clone().sub(P),Z=R.clone().sub(P).negate(),Yv=Z.clone().cross(X).normalize(),o=P.clone().add(Q).add(R).add(pt(t1,ep/2,new T.Vector3())).multiplyScalar(.25).addScaledVector(Yv,.012);m4.makeBasis(X,Yv,Z).setPosition(o);met(I.lig,m4)}}
  return true}
 let tP=0,rang=0;const nul=new T.Matrix4().makeScale(0,0,0);
 return{G,S,etat,J,
  /** premier signal devant la voiture, à moins de R mètres */
  devant(p,dx,dz,av,R){let m=R,f=null;for(const s of S){const u=s.x-p.x,w=s.z-p.z,l=u*dx+w*dz-av;if(l<-.6||l>m)continue;if(s.dx*dx+s.dz*dz<.7)continue;const t=-(u*-s.dz+w*s.dx);if(t<(s.un?-s.h:0)-1||t>s.h+1.2)continue;m=l;f=s}return f?{f,d:Math.max(0,m)}:null},
  suit(dt,loin){const c=cam.position;if((tP-=dt)<=0&&!loin){tP=.1;let n=0;for(let i=0;i<S.length&&n<3;i++){const s=S[rang=(rang+1)%S.length];if(s.pose||Math.hypot(s.x-c.x,s.z-c.z)>(s.att?60:130))continue;n++;if(!pose(s))s.att=true}}
   hal.material.opacity=.06+.22*U.nuit.value;let ch=false,h=0;for(const s of S){if(s.k||s.vis===null)continue;const e=etat(s).c;if(e!==s.vis){s.vis=e;ch=true;for(let r=0;r<2;r++)ORD.forEach((o,i)=>len.setColorAt(s.l+r*3+i,k3.setRGB(...(o===e?TEINTES:ETEINT)[o])))}}
   if(ch){len.instanceColor.needsUpdate=true;for(const s of S)if(s.k===0&&s.H){hal.setMatrixAt(h,s.H[ORD.indexOf(s.vis)]);hal.setColorAt(h++,k3.setRGB(...TEINTES[s.vis]))}hal.count=h;hal.instanceMatrix.needsUpdate=true;if(hal.instanceColor)hal.instanceColor.needsUpdate=true}}}}
