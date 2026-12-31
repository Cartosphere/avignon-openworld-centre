// Quai de la Ligne : feux tricolores qui changent, et bac du Rocher des Doms qui fait la navette avec la Barthelasse. On peut monter à bord quand il est à quai.
import * as T from 'three';
import {toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
const CYCLE=64,COUL={r:[2.6,.16,.10],o:[2.6,1.05,.10],v:[.18,2.1,.95],R:[2.4,.14,.10],V:[.18,2.,.8]};
/** lampe allumée d'un groupe à l'instant t ; groupes 0 et 2 : boulevard, 1 et 3 : sortie de la porte. Durées supposées. */
export function allume(k,gr,t){const u=(((t+(gr>1?23:0))%CYCLE)+CYCLE)%CYCLE,bd=gr%2===0,v=bd?u<38:u>=44&&u<58,o=bd?u>=38&&u<41:u>=58&&u<61,p=bd?u>=45&&u<57:u>=3&&u<34;return k==='v'?v:k==='o'?o:k==='r'?!v&&!o:k==='V'?p:!p}
/** trajectoire lisse passant par des repères [t, x, y, cap] ; immobile entre deux repères égaux */
export function trajet(Q,t,o){let i=0;while(i<Q.length-2&&t>=Q[i+1][0])i++;const a=Q[i],b=Q[i+1],h=b[0]-a[0],u=Math.min(1,Math.max(0,(t-a[0])/h)),u2=u*u,u3=u2*u,p=j=>{if(j<=0||j>=Q.length-1)return[0,0,0];const A=Q[j-1],B=Q[j],C=Q[j+1],ar=A[1]===B[1]&&A[2]===B[2]||C[1]===B[1]&&C[2]===B[2];return[1,2,3].map(k=>ar?0:(C[k]-A[k])/(C[0]-A[0]))},m=p(i),n=p(i+1);
 for(let k=0;k<3;k++)o[k]=(2*u3-3*u2+1)*a[k+1]+(u3-2*u2+u)*h*m[k]+(3*u2-2*u3)*b[k+1]+(u3-u2)*h*n[k];return o}
function signaux(L,{M,U}){const G=new T.Group(),n=L.length,O=M(0,0,0),W=new T.Matrix4(),q=new T.Quaternion(),e=new T.Vector3(1,1,1),nul=new T.Matrix4().makeScale(0,0,0),P=[],H=[];
 const c=document.createElement('canvas');c.width=c.height=64;const x=c.getContext('2d'),g=x.createRadialGradient(32,32,2,32,32,32);g.addColorStop(0,'#ffff');g.addColorStop(.25,'#fff6');g.addColorStop(1,'#fff0');x.fillStyle=g;x.fillRect(0,0,64,64);
 const a=new T.InstancedMesh(new T.CircleGeometry(1,16),new T.MeshBasicMaterial({color:0xffffff}),n),h=new T.InstancedMesh(new T.PlaneGeometry(2,2),new T.MeshBasicMaterial({map:new T.CanvasTexture(c),transparent:true,depthWrite:false,blending:T.AdditiveBlending,fog:false}),n),k=new T.Color();
 L.forEach(([px,py,pz,an,r,s],i)=>{const p=M(px,py,pz),d=M(Math.cos(an),Math.sin(an),0).sub(O).normalize();q.setFromAxisAngle(new T.Vector3(0,1,0),Math.atan2(d.x,d.z));P.push(new T.Matrix4().compose(p,q,e.set(r,r,r)));H.push(new T.Matrix4().compose(p.clone().addScaledVector(d,.03),q,e.set(r*5,r*5,1)));k.setRGB(...COUL[s]);a.setColorAt(i,k);h.setColorAt(i,k)});
 a.frustumCulled=h.frustumCulled=false;a.renderOrder=h.renderOrder=2;G.add(a,h);const ctr=M(L[0][0],L[0][1],L[0][2]);let mem='';
 return{G,ctr,maj(t){let s='';for(const l of L)s+=allume(l[5],l[6],t)?1:0;h.material.opacity=.05+.20*U.nuit.value;if(s===mem)return;mem=s;for(let i=0;i<n;i++){a.setMatrixAt(i,s[i]==='1'?P[i]:nul);h.setMatrixAt(i,s[i]==='1'?H[i]:nul)}a.instanceMatrix.needsUpdate=h.instanceMatrix.needsUpdate=true}}}
export async function rive({d,feux,M,nuit,U,pied,cap,cam,etat,libere,dit,selle}){
 const G=new T.Group(),lire=(u,f)=>fetch(u).then(r=>r.ok?r[f]():Promise.reject(new Error(u))),[j,b,L]=await Promise.all([lire(d+'bac.json','json'),lire(d+'bac.bin','arrayBuffer'),lire(feux,'json').catch(()=>null)]);G.name='quai';
 const S=L?.length?signaux(L,{M,U}):null;if(S)G.add(S.G);
 const geo=([o,n])=>{let g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(b,o,n*3),3));g.setAttribute('color',new T.BufferAttribute(new Uint8Array(b,o+n*12,n*3),3,true));g=toCreasedNormals(g,.5);g.computeBoundingSphere();return g};
 const corps=new T.MeshStandardMaterial({vertexColors:true,roughness:.42,envMapIntensity:.9,side:T.DoubleSide}),vitre=new T.MeshStandardMaterial({color:0x8fa6a8,roughness:.05,transparent:true,opacity:.24,depthWrite:false,side:T.DoubleSide,envMapIntensity:1.5});nuit(corps,'tr');nuit(vitre,'tv','outgoingLight+=vec3(1.,.74,.44)*.34*uNuit;');
 const B=new T.Group(),v=new T.Mesh(geo(j.vitre),vitre);v.renderOrder=3;B.add(new T.Mesh(geo(j.corps),corps),v);B.name='bac';G.add(B);
 const o=[0,0,0],Q=j.quais,D=new T.Vector3(),w=new T.Vector3(),pc=M(125,360,0),O=M(0,0,0);let t=0,bord=false,cote=-1,rot=0;
 // 0 : Rocher des Doms, 1 : Barthelasse, -1 : en route
 const quai=()=>t<Q[1][0]?0:t>=Q[j.nord][0]&&t<Q[j.nord+1][0]?1:-1,RIVE=j.rives.map(([x,y])=>M(x,y,0)),ICI=['au pied du rocher des Doms','sur l’île de la Barthelasse'],VERS=['au Rocher des Doms','à la Barthelasse'];
 const bt=document.createElement('button');bt.id='b-bac';bt.type='button';bt.hidden=true;document.body.append(bt);const doigt=matchMedia('(pointer:coarse)').matches,dire=s=>{const x=s+(doigt?'':' (E)');if(bt.textContent!==x)bt.textContent=x};
 function monte(){bord=true;bt.hidden=true;etat.vol=false;pied.copy(passager());document.body.classList.add('bord');const r=RIVE[1-quai()];etat.lac=Math.atan2(-(r.x-B.position.x),-(r.z-B.position.z));etat.tan=-.03;dit?.(`À bord. Le bac part pour ${quai()?'le Rocher des Doms':'l’île de la Barthelasse'}.`,5)}
 function descend(){const r=RIVE[Math.max(0,quai())];bord=false;bt.hidden=true;libere(r);dit?.(`Vous voilà ${ICI[Math.max(0,quai())]}.`,4)}
 const agit=()=>{if(bt.hidden)return;bord?descend():monte();document.querySelector('canvas')?.focus()};bt.onclick=agit;
 addEventListener('keydown',e=>{if(e.code!=='KeyE'||bt.hidden&&!bord||e.repeat||e.ctrlKey||e.metaKey||e.altKey||e.target.matches('input,dialog *'))return;e.preventDefault();e.stopImmediatePropagation();agit()},{capture:true});
 function place(){trajet(Q,t,o);const c=o[2]*Math.PI/180,a=U.t.value;B.position.copy(M(o[0],o[1],j.ze+.03*Math.sin(a*.9)));D.copy(M(Math.sin(c),Math.cos(c),0)).sub(O);const y=Math.atan2(-D.z,D.x);let k=y-rot;k=Math.atan2(Math.sin(k),Math.cos(k));rot=y;B.rotation.set(.010*Math.sin(a*.7),y,.006*Math.sin(a*1.1+1),'YXZ');return k}
 const passager=()=>w.set(-3.3,.94,.0).applyAxisAngle(Y,rot).add(B.position);const Y=new T.Vector3(0,1,0);place();S?.maj(0);
 return{G,B,get t(){return t},set t(x){t=x;place()},get bord(){return bord},monte,descend,quai,
  // remplace la marche tant que l'on est à bord
  vogue(){if(etat.vol||w.distanceToSquared(pied)>9){bord=false;return}const p=passager();pied.copy(p);cam.position.set(p.x,p.y+cap.oeil,p.z);cam.rotation.set(etat.tan,etat.lac,0)},
  suit(dt,vol){document.body.classList.toggle('bord',bord);t+=dt;if(t>=j.cycle)t-=j.cycle;const k=place();if(bord)etat.lac+=k;const q=quai();
   const r=q<0?null:RIVE[q],pres=r&&!vol&&!selle()&&(bord||Math.hypot(pied.x-B.position.x,pied.z-B.position.z)<17)&&!(bord&&q===cote);if(!bord)cote=q;else if(q<0)cote=-1;
   if(pres)dire(bord?`Descendre ${VERS[q]}`:'Monter à bord du bac');if(bt.hidden!==!pres)bt.hidden=!pres;
   B.visible=cam.position.distanceToSquared(B.position)<1.2e6;if(S){const l=S.ctr.distanceToSquared(cam.position)<3e5;S.G.visible=l;if(l)S.maj(U.t.value)}}}}
