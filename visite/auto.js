// Voiture : on la prend où l'on veut et l'on roule librement. Habitacle entièrement construit en géométrie, sans marque. Rues ouvertes aux voitures : OpenStreetMap.
// Repère de la voiture : origine au sol, au milieu, avant vers -z.
import * as T from 'three';import {klaxon as tuut,porte,moteur} from './sons.js';
const $=s=>document.querySelector(s),lim=T.MathUtils.clamp,V=(x,y,z)=>new T.Vector3(x,y,z),douce=matchMedia('(prefers-reduced-motion:reduce)');
const EMP=2.51,DL=1.99,DW=.875,OEIL=V(-.36,1.22,.12),TEINTE=0x17382b;
// ---------- petites géométries
function fond(L){let n=0,m=0;for(const g of L){n+=g.attributes.position.count;m+=g.index.count}const P=new Float32Array(n*3),N=new Float32Array(n*3),I=new Uint32Array(m);let a=0,b=0;
 for(const g of L){P.set(g.attributes.position.array,a*3);N.set(g.attributes.normal.array,a*3);for(let i=0;i<g.index.count;i++)I[b+i]=g.index.array[i]+a;a+=g.attributes.position.count;b+=g.index.count;g.dispose()}
 const r=new T.BufferGeometry();r.setAttribute('position',new T.BufferAttribute(P,3));r.setAttribute('normal',new T.BufferAttribute(N,3));r.setIndex(new T.BufferAttribute(I,1));return r}
/** nappe lissée tendue sur une grille de points G[i][j] */
function nappe(G,vers){const P=[],I=[],m=G[0].length;for(const l of G)for(const p of l)P.push(...p);for(let i=0;i<G.length-1;i++)for(let j=0;j<m-1;j++){const a=i*m+j;I.push(a,a+1,a+m,a+1,a+m+1,a+m)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(I);g.computeVertexNormals();
 const N=g.attributes.normal,k=(G.length>>1)*m+(m>>1);if(N.getX(k)*vers[0]+N.getY(k)*vers[1]+N.getZ(k)*vers[2]<0){for(let i=0;i<I.length;i+=3)[I[i+1],I[i+2]]=[I[i+2],I[i+1]];g.setIndex(I);g.computeVertexNormals()}return g}
/** pavé aux arêtes arrondies */
function pave(x,y,z,w,h,d,r=.03,rx=0){const g=new T.BoxGeometry(w,h,d,8,8,8),p=g.attributes.position,c=V(0,0,0),q=V(0,0,0),S=[w/2,h/2,d/2],e=(v,s)=>{const t=v/s,a=Math.abs(t),k=a<.3?a*2:.6+(a-.3)*.571;return Math.sign(t)*Math.min(1,s>r*1.01&&a>.01?1-(1-k)*(r*2.2/s<1?r*2.2/s*1.9:1):a)*s};
 for(let i=0;i<p.count;i++){q.set(e(p.getX(i),S[0]),e(p.getY(i),S[1]),e(p.getZ(i),S[2]));c.set(lim(q.x,-S[0]+r,S[0]-r),lim(q.y,-S[1]+r,S[1]-r),lim(q.z,-S[2]+r,S[2]-r));q.sub(c);if(q.lengthSq()>1e-12)q.setLength(r);g.attributes.normal.setXYZ(i,...(q.lengthSq()>1e-12?q.clone().normalize():V(0,1,0)).toArray());q.add(c);p.setXYZ(i,q.x,q.y,q.z)}
 if(rx)g.rotateX(rx);g.translate(x,y,z);return g}
const tube=(p,r,s=8,n=0)=>new T.TubeGeometry(new T.CatmullRomCurve3(p,false,'centripetal'),n||(p.length-1)*8,r,s);
/** montant : barre à section aplatie entre deux points */
function montant(a,b,l,e,cote){const d=b.clone().sub(a),n=V(cote,.25,0).normalize(),t=d.clone().normalize(),u=n.clone().cross(t).normalize(),v=t.clone().cross(u),G=[];for(let i=0;i<=10;i++){const c=a.clone().addScaledVector(d,i/10),k=1+.35*(1-i/10),R=[];for(let j=0;j<=12;j++){const w=j/12*Math.PI*2,x=Math.cos(w),y=Math.sin(w);R.push(c.clone().addScaledVector(u,Math.sign(x)*Math.abs(x)**.7*l*k).addScaledVector(v,Math.sign(y)*Math.abs(y)**.7*e).toArray())}G.push(R)}const g=nappe(G,[0,0,0]);const q=g.attributes.position,N=g.attributes.normal,o=a.clone().add(b).multiplyScalar(.5);/* normales vers l'extérieur de la barre */let s=0;for(let i=0;i<q.count;i++){const c=V(q.getX(i),q.getY(i),q.getZ(i)).sub(a),h=c.dot(t);c.addScaledVector(t,-h);s+=c.x*N.getX(i)+c.y*N.getY(i)+c.z*N.getZ(i)}if(s<0){const I=g.index;for(let i=0;i<I.count;i+=3){const x=I.getX(i+1);I.setX(i+1,I.getX(i+2));I.setX(i+2,x)}g.computeVertexNormals()}return g}
function ecran(w,h,l,ht){const c=document.createElement('canvas');c.width=w;c.height=h;const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.generateMipmaps=false;t.minFilter=T.LinearFilter;const m=new T.Mesh(new T.PlaneGeometry(l,ht),new T.MeshBasicMaterial({map:t,fog:false}));return{x:c.getContext('2d'),t,m,w,h}}
function habitacle(){
 const G=new T.Group();G.name='voiture';G.rotation.order='YXZ';const mat=(c,r,m=0,x={})=>new T.MeshPhysicalMaterial({color:c,roughness:r,metalness:m,...x}),met=(L,m,p=G)=>{const o=new T.Mesh(fond(L),m);o.receiveShadow=true;p.add(o);return o};
 const PL=mat(0x1d1e20,.82),NO=mat(0x101113,.6),TI=mat(0x4b4a46,.95),CI=mat(0xb3aa98,.96,0,{side:T.DoubleSide}),PE=mat(TEINTE,.42,.1,{clearcoat:.55,clearcoatRoughness:.2,envMapIntensity:.6}),CU=mat(0x26211d,.62),MI=mat(0xdfe4e8,.03,1),AL=mat(0xa9acaf,.32,1);
 // capot : bombé, deux nervures, ailes qui remontent
 {const g=[];for(let i=0;i<=16;i++){const s=i/16,z=-.98-.97*s,l=[];for(let j=0;j<=24;j++){const u=j/12-1,w=.80-.09*s*s*s,a=Math.abs(u);l.push([u*w,.945-.10*s-.075*s**4-.035*u*u-.11*Math.max(0,a-.86)/.14*(.4+.6*s)+.012*Math.exp(-(((a-.62)/.07)**2)),z+.10*(1-u*u)*-s])}g.push(l)}met([nappe(g,[0,1,0])],PE)}
 // planche de bord
 {const pr=[[-1.0,.945],[-.86,.965],[-.70,.972],[-.58,.965],[-.535,.945],[-.52,.915],[-.525,.87],[-.50,.80],[-.47,.70],[-.44,.60],[-.50,.50],[-.62,.42]],g=pr.map(([z,y])=>{const l=[];for(let j=0;j<=20;j++){const u=j/10-1;l.push([u*.76,y-.012*u*u*(y>.9?1:0),z+.05*u*u])}return l});met([nappe(g,[0,1,.6])],PL)}
 met([pave(-.36,.985,-.60,.34,.06,.13,.022,-.12),pave(0,.80,-.505,.30,.05,.03,.012),...[-.66,.66].map(x=>pave(x,.86,-.50,.13,.06,.03,.014)),pave(.05,.50,.02,.22,.30,.95,.05),pave(.0,.66,-.12,.05,.10,.06,.02)],NO);
 met([pave(0,.832,-.500,.30,.006,.028,.003),...[-.66,.66].map(x=>pave(x,.898,-.497,.13,.005,.028,.002)),pave(.36,.835,-.522,.34,.006,.03,.003)],AL);
 // sièges
 const siege=(x,z)=>[pave(x,.50,z-.18,.50,.16,.52,.07,.10),pave(x,.83,z+.14,.48,.66,.15,.07,.24),...[-1,1].map(s=>pave(x+s*.215,.80,z+.10,.09,.52,.17,.04,.24)),pave(x,1.235,z+.245,.27,.19,.10,.045,.18)];
 met([...siege(.36,.36),pave(0,.50,1.02,1.26,.17,.5,.07,.08),pave(0,.80,1.30,1.26,.60,.15,.07,.32),...siege(-.36,.42)],TI);
 met([.36,-.36].flatMap(x=>[-1,1].map(s=>tube([V(x+s*.06,1.05,.52),V(x+s*.06,1.16,.60)],.007))),AL);
 // plancher, portes, tablette arrière
 met([pave(0,.27,.2,1.5,.06,2.5,.02),pave(0,.93,1.55,1.20,.03,.36,.012)],NO);
 for(const s of[-1,1]){const f=[];for(let i=0;i<=14;i++){const z=-.98+2.55*i/14,l=[];for(const[y,x]of[[.30,.70],[.45,.715],[.60,.70],[.66,.655],[.70,.655],[.73,.71],[.85,.735],[.93,.745],[.955,.765],[.955,.80]])l.push([s*x*(z>1?1-.08*(z-1):1),y+(z>0?.02*z:0),z]);f.push(l)}met([nappe(f,[-s,.2,0])],PL);
  met([pave(s*.66,.695,.02,.07,.035,.55,.015)],CU);met([tube([V(s*.70,.80,-.33),V(s*.675,.80,-.31),V(s*.675,.80,-.20),V(s*.70,.80,-.18)],.008)],AL);
  // montants, brancards de toit
  met([montant(V(s*.735,.94,-.97),V(s*.585,1.425,-.13),.019,.017,s),montant(V(s*.745,.95,.42),V(s*.60,1.43,.40),.050,.022,s),montant(V(s*.70,.97,1.42),V(s*.555,1.40,1.12),.085,.024,s)],CI);
  met([tube([V(s*.585,1.425,-.13),V(s*.605,1.452,.3),V(s*.60,1.45,.8),V(s*.555,1.40,1.15)],.034,10)],CI);
  // rétroviseur extérieur
  met([pave(s*.93,1.01,-.60,.19,.125,.085,.04),tube([V(s*.76,.955,-.62),V(s*.86,.975,-.61)],.022)],PE);{const m=met([pave(0,0,0,.155,.092,.006,.003)],MI);m.position.set(s*.93,1.01,-.556);m.rotation.y=-s*.22}}
 // pavillon : traverse avant, toit vitré, lunette arrière
 {const b=(z0,z1,y,x0)=>{const g=[];for(let i=0;i<=4;i++){const z=z0+(z1-z0)*i/4,l=[];for(let j=0;j<=12;j++){const u=j/6-1;l.push([u*x0,y+.028*(1-u*u)-.018*Math.cos(i/4*Math.PI*2)*0,z-.04*(1-u*u)*(z0<0?1:0)])}g.push(l)}return nappe(g,[0,-1,0])};met([b(-.14,.02,1.425,.59),b(.98,1.16,1.41,.57)],CI);
  const v=new T.Mesh(b(.02,.98,1.44,.585),mat(0x20262a,.06,0,{transparent:true,opacity:.22,depthWrite:false,side:T.DoubleSide}));v.renderOrder=3;G.add(v)}
 for(const x of[-.36,.36])met([pave(x,1.415,-.055,.30,.018,.13,.008)],CI);
 met([pave(0,1.355,-.115,.235,.068,.03,.018),tube([V(0,1.36,-.13),V(0,1.44,-.15)],.009)],NO);{const m=met([pave(0,0,0,.215,.052,.004,.002)],MI);m.position.set(0,1.355,-.0985);m.rotation.set(.10,-.32,0)}
 // volant
 const C=new T.Group(),Vo=new T.Group();C.position.set(-.36,.845,-.30);C.rotation.x=-.42;C.add(Vo);G.add(C);
 {const a=new T.TorusGeometry(.176,.0155,14,64);a.scale(1,.96,1);met([a],CU,Vo);met([pave(0,-.004,-.012,.14,.105,.045,.022),pave(-.105,-.006,-.008,.11,.036,.016,.008),pave(.105,-.006,-.008,.11,.036,.016,.008),pave(0,-.105,-.008,.036,.11,.016,.008)],NO,Vo);met([-1,1].flatMap(s=>[pave(s*.098,.004,.003,.05,.02,.006,.003)]),AL,Vo);const co=new T.CylinderGeometry(.035,.045,.22,20);co.rotateX(Math.PI/2);co.translate(0,-.01,-.13);met([co,...[-1,1].map(s=>pave(s*.13,.03,-.06,.15,.014,.02,.006))],NO,C)}
 // écrans : compteur au-dessus du volant, plan au centre
 const cp=ecran(384,128,.27,.09);cp.m.position.set(-.36,1.004,-.533);cp.m.rotation.x=-.18;G.add(cp.m);met([pave(-.36,1.004,-.545,.29,.108,.016,.008,-.18),pave(0,.955,-.525,.268,.172,.016,.008,-.16)],NO);
 const gp=ecran(384,240,.25,.156);gp.m.position.set(0,.956,-.5145);gp.m.rotation.x=-.16;G.add(gp.m);
 // essuie-glaces, couchés au pied du pare-brise
 const EG=[-.50,.16].map(x=>{const o=new T.Group(),p=new T.Group();o.position.set(x,.965,-.985);o.rotation.x=-1.044;p.rotation.z=-1.46;o.add(p);G.add(o);met([pave(0,.24,.012,.012,.48,.008,.004),pave(.012,.30,.006,.008,.42,.012,.003)],NO,p);return p});
 return{G,Vo,cp,gp,EG,MI}}
export async function auto({sc,cam,K,joy,cap,pied,sonde,pousse,dans,bon,va,etat,cv,M,local,dit,selle,quitteVelo,mode,temps,nuit,eau,gens,croix}){
 const J=await fetch('data/auto.json').then(r=>r.ok?r.json():Promise.reject(new Error('auto.json'))),H=habitacle();H.G.visible=false;sc.add(H.G);
 // ---------- rues : tronçons rangés par cases de 40 m
 const C=new Map(),S=[],cle=(i,j)=>i*4096+j;for(const r of[...J.rues,...J.pietonnes??[]]){let x=r[5]/10,y=r[6]/10;for(let k=7;k<r.length;k+=2){const u=x+r[k]/10,w=y+r[k+1]/10,s={a:x,b:y,c:u,d:w,L:Math.hypot(u-x,w-y),r};S.push(s);for(let i=Math.floor((Math.min(x,u)-12)/40);i<=Math.floor((Math.max(x,u)+12)/40);i++)for(let j=Math.floor((Math.min(y,w)-12)/40);j<=Math.floor((Math.max(y,w)+12)/40);j++){const q=cle(i+1e3,j+1e3);C.has(q)?C.get(q).push(s):C.set(q,[s])}x=u;y=w}}
 const VIDE=[],pres=(x,y)=>C.get(cle(Math.floor(x/40)+1e3,Math.floor(y/40)+1e3))??VIDE,proj=(s,x,y,o)=>{const t=lim(((x-s.a)*(s.c-s.a)+(y-s.b)*(s.d-s.b))/(s.L*s.L||1),0,1);o.x=s.a+(s.c-s.a)*t;o.y=s.b+(s.d-s.b)*t;o.d=Math.hypot(o.x-x,o.y-y);o.s=s;o.t=t;return o};
 const marge=s=>s.r[2]+(s.r[0]>5?1.6:s.r[0]>3?1.7:2.2),O={},Bo={};/** tronçon le plus proche, compté depuis le bord de la chaussée */
 function rue(x,y){let m=1e9;Bo.s=null;for(const s of pres(x,y)){proj(s,x,y,O);const e=O.d-marge(s);/* à égalité, la rue ouverte aux voitures l'emporte sur la zone piétonne */if((e<m&&!(s.r[0]===7&&m<0&&Bo.s.r[0]!==7))||(e<0&&s.r[0]!==7&&Bo.s?.r[0]===7)){m=e;Object.assign(Bo,O);Bo.e=e}}return Bo.s?Bo:null}
 // ---------- état
 let bord=false,la=false,a=0,s=0,dl=0,pen=0,rou=0,y0=0,off=0,lacP=0,calme=9,acc=0,tG=0,tI=0,ra=0,vr=0,tq=[0,0],rq=[0,0],tk=0,tE=9,tV=0,vMax=99,ici=null,nomR='',tS=0,tT=0,cT=0,cx=0,cz=0,essuie=0,sec=0;const p=V(0,0,0),w=V(0,0,0),o=V(0,0,0),ray=new T.Ray(),A={x:0,y:0,z:0,dx:0,dz:1,a:0,i:0,v:0,la:false,bord:false,c:TEINTE,ro:0};
 const sous=(x,y,z)=>{ray.origin.set(x,y,z);ray.direction.set(0,-1,0);return sonde(ray)?.point.y??null},bt=$('#b-auto');
 function klaxon(){tuut(0,1,.26);tk=.5;const g=gens();if(g)g.E.klax={x:p.x,z:p.z,t:g.t}}
 // passage en douceur entre la rue et le siège : l'oeil glisse d'un point à l'autre, sans saut
 const de=V(0,0,0);let tr=0,dy=0,dx_=0;const depart=()=>{if(douce.matches)return;de.copy(cam.position);dy=cam.rotation.y;dx_=cam.rotation.x;tr=1},glisse=()=>{if(tr<=0)return;tr=Math.max(0,tr-dtr/.75);if(cam.position.distanceTo(de)>9){tr=0;return}const k=tr*tr*(3-2*tr),e=(x,y)=>x+Math.atan2(Math.sin(y-x),Math.cos(y-x))*k;cam.position.lerp(de,k);cam.rotation.y=e(cam.rotation.y,dy);cam.rotation.x+=(dx_-cam.rotation.x)*k;cam.rotation.z*=1-k};let dtr=0,pT=null;
 let attd=false;const PA=$('#feu'),NOM={v:'Vert',o:'Orange',r:'Rouge'};let der=null,lent=0,memF='';
 const bouton=()=>{bt.setAttribute('aria-pressed',bord);bt.querySelector('.t-auto').textContent=bord&&document.body.classList.contains('tactile')?'Sortir':'En voiture';document.body.classList.toggle('conduit',bord);if(!bord){PA.hidden=true;memF='';der=null}$('#b-pied').setAttribute('aria-pressed',!bord&&!selle()&&!etat.maq)};
 const publie=()=>{A.x=p.x;A.y=p.y;A.z=p.z;A.dx=-Math.sin(a);A.dz=-Math.cos(a);A.a=a+Math.PI;A.i=pen;A.v=s;A.la=la;A.bord=bord;const g=gens();if(g)g.E.auto=A};
 // ---------- trouver une place dans la rue
 const occupe=(x,z)=>{const g=gens();if(!g)return false;for(const v of g.VO)if(v.vu&&Math.hypot(v.x-x,v.z-z)<5.4)return true;for(const v of g.PK)if(v.r<=.93&&Math.abs(v.x-x)<5&&Math.hypot(v.x-x,v.z-z)<2.6)return true;return false};
 function gare(x,y,yRef,vue){const L=[];for(const q of S){if(q.r[0]>5||Math.abs((q.a+q.c)/2-x)>q.L/2+400||Math.abs((q.b+q.d)/2-y)>q.L/2+400)continue;L.push(proj(q,x,y,{}))}L.sort((a,b)=>a.d-b.d);
  for(const c of L.slice(0,60)){const q=c.s,ux=(q.c-q.a)/q.L,uy=(q.d-q.b)/q.L,hw=q.r[2];let e=M(ux,uy,0).sub(M(0,0,0)),k=1;if(!q.r[1]&&e.x*vue.x+e.z*vue.z<0)k=-1;const de=q.r[1]?Math.max(0,hw-1.9):q.r[0]<3?hw/2:Math.min(.95,hw/2);
   const an=Math.atan2(-e.x*k,-e.z*k);for(const av of[0,6,-6,12,-12])for(const la of[de,de-.8,0,de+1.3,de-1.6,-de,de+2.6,de-2.6]){const t=c.t*q.L+av;if(t<-.5||t>q.L+.5)continue;const X=q.a+ux*t+uy*k*la,Y=q.b+uy*t-ux*k*la,P=M(X,Y,0),R={P,an,n:J.noms[q.r[4]],d:c.d,x:X,y:Y,ux:ux*k,uy:uy*k};let h=sous(P.x,yRef,P.z);if(h===null){if(!dans(V(P.x,0,P.z)))return{...R,loin:true};continue}P.y=h;if(!dans(P))return{...R,loin:true};if(occupe(P.x,P.z))continue;
    /* un rebord ou une terrasse peut surplomber la rue : on essaie aussi le sol d'en dessous */for(let n=0;n<2&&h!==null;n++,h=sous(P.x,h-1.9,P.z)){P.y=h;if(tient(P,an))return R}}}return null}
 // la voiture tient ici, roues à plat, et peut avancer de quelques mètres
 const b_=V(0,0,0),roues=(P,an)=>{const n=Math.sin(an),c=Math.cos(an);let m=-1e9;for(const[l,f]of[[-.75,-1.25],[.75,-1.25],[-.75,1.25],[.75,1.25]]){const h=sous(P.x+c*l+n*f,P.y+.9,P.z-n*l+c*f);if(h===null||Math.abs(h-P.y)>.5)return null;m=Math.max(m,h)}return m};
 /* une voiture garée dans le passage */const garees=(P,an,L)=>{const n=Math.sin(an),c=Math.cos(an),D=gens().DIM;for(const v of L){const sn=Math.sin(v.a),cs=Math.cos(v.a);for(const[l,f]of Ci){const x=P.x+c*l+n*f-v.x,z=P.z-n*l+c*f-v.z;if(Math.abs(x*sn+z*cs)<D[v.t][1]/2+.47&&Math.abs(x*cs-z*sn)<D[v.t][0]/2+.47)return true}}return false};
 function tient(P,an){const g=gens(),PG=g?.E.voitures?g.PK.filter(v=>v.r<=.93&&Math.abs(v.x-P.x)<12&&Math.abs(v.z-P.z)<12&&Math.abs(v.y-P.y)<2):[];b_.copy(P);for(let f=0;f<5;f+=.5){b_.x=P.x-Math.sin(an)*f;b_.z=P.z-Math.cos(an)*f;const h=sous(b_.x,b_.y+.9,b_.z);if(h===null||Math.abs(h-b_.y)>.5)return false;b_.y=h;const m=roues(b_,an);if(m===null)return false;if(PG.length&&garees(b_,an,PG))return false;const y=b_.y;b_.y=m;if(heurte(b_,an,true)>(f?.25:.1))return false;b_.y=y}return true}
 // ---------- la carrosserie contre les murs : six cercles ; rend le déplacement subi
 const Ci=[[-.45,-1.55],[.45,-1.55],[-.45,0],[.45,0],[-.45,1.55],[.45,1.55]],g_=V(0,0,0),r_=V(0,0,0);let tour=0;
 function heurte(P,an,sec_){const r=cap.r,h=cap.h,sn=Math.sin(an),cs=Math.cos(an);g_.copy(pied);cap.r=.42;cap.h=1.4;let X=0,Z=0,m=0;tour=0;for(const[l,f]of Ci){const x=P.x+cs*l+sn*f,z=P.z-sn*l+cs*f,y=P.y-f*Math.tan(pen)*(sec_?0:1);pied.set(x,y,z);pousse();const dx=pied.x-x,dz=pied.z-z,d=Math.hypot(dx,dz);if(d>1e-4){if(d>m)m=d;if(Math.abs(dx)>Math.abs(X))X=dx;if(Math.abs(dz)>Math.abs(Z))Z=dz;/* bras de levier : un choc à l'avant fait tourner la caisse */tour+=(f*(dx*cs-dz*sn))*.10}}cap.r=r;cap.h=h;pied.copy(g_);r_.set(X,0,Z);return m}
 function pose(P,an,garde){if(!garde){depart();porte(.45)}p.copy(P);a=an;s=dl=acc=ra=vr=0;tq=[0,0];rq=[0,0];pen=rou=0;y0=P.y;la=bord=true;vMax=99;tV=0;ici=null;nomR='';if(!garde){off=0;etat.tan=-.05}etat.lac=a+off+vr;lacP=etat.lac;pied.copy(p);bon.copy(p);H.G.visible=true;assiette(1);bouton();publie()}
 let attente=false;async function monte(){if(bord||attente)return;if(etat.maq)mode(false);if(selle())quitteVelo();etat.vol=false;
  if(la&&p.distanceTo(pied)<9){pose(p.clone(),a);conseil();return}
  const vue=V(-Math.sin(etat.lac),0,-Math.cos(etat.lac)),[x,y]=local(pied);let g=gare(x,y,pied.y+6,vue);if(!g){dit('Aucune rue ouverte aux voitures près d’ici.');return}
  if(g.loin){attente=true;try{await va([g.n||'Avignon',g.x,g.y,g.x+g.ux*20,g.y+g.uy*20,20]);const q=local(pied);g=gare(q[0],q[1],pied.y+6,vue)}finally{attente=false}if(!g||g.loin){dit('La rue n’est pas encore chargée. Réessayez dans un instant.');return}}
  pose(g.P,g.an);if(g.d>35)dit(`Votre voiture vous attendait ${g.n?'ici : '+g.n:'dans la rue la plus proche'}.`,5);else conseil()}
 const conseil=()=>dit(matchMedia('(pointer:coarse)').matches?'Poussez le manche pour avancer et tourner, tirez pour freiner. « Sortir » pour descendre.':'Z accélérer, S freiner ou reculer, Q et D tourner, Maj rouler plus vite, Espace klaxonner, E sortir.',7);
 function descend(){if(!bord)return;depart();porte(.1);moteur(0,0,false);bord=false;s=0;H.G.visible=false;const c=Math.cos(a),n=Math.sin(a);let ok=false;for(const l of[-1.45,1.45,-1.9,1.9]){for(const f of[.1,-1.2,1.6]){pied.set(p.x+c*l+n*f,p.y,p.z-n*l+c*f);const h=sous(pied.x,p.y+1,pied.z);if(h===null||Math.abs(h-p.y)>.45||occupe(pied.x,pied.z))continue;pied.y=h;w.copy(pied);pousse();if(Math.hypot(pied.x-w.x,pied.z-w.z)<.08&&dans(pied)){ok=true;break}}if(ok)break}if(!ok)pied.copy(p);bon.copy(pied);etat.v.set(0,0,0);etat.tan=0;bouton();publie()}
 // ---------- assiette sur le sol : quatre roues
 function assiette(k){const n=Math.sin(a),c=Math.cos(a),q=[];for(const[l,f]of[[-.75,-1.25],[.75,-1.25],[-.75,1.25],[.75,1.25]])q.push(sous(p.x+c*l+n*f,p.y+1.05,p.z-n*l+c*f));const v=q.filter(h=>h!==null&&Math.abs(h-p.y)<.8);if(!v.length)return;const m=q.map(h=>h!==null&&Math.abs(h-p.y)<.8?h:p.y),h=(m[0]+m[1]+m[2]+m[3])/4;p.y=h;pen+=(Math.atan2((m[0]+m[1]-m[2]-m[3])/2,2.5)-pen)*k;rou+=(Math.atan2((m[1]+m[3]-m[0]-m[2])/2,1.5)-rou)*k}
 // ---------- conduite
 let tZ=0;function roule(dt){
  const jx=joy.x,jy=joy.y,av=Math.min(1,(K.KeyW||K.ArrowUp?1:0)+Math.max(0,jy)),fr=Math.min(1,(K.KeyS||K.ArrowDown?1:0)+Math.max(0,-jy)),tg=lim((K.KeyD||K.ArrowRight?1:0)-(K.KeyA||K.ArrowLeft?1:0)+jx*Math.abs(jx),-1,1),vite=K.ShiftLeft||K.ShiftRight||joy.court;
  const m=Math.atan2(Math.sin(etat.lac-lacP),Math.cos(etat.lac-lacP));off=lim(off+m,-2.7,2.7);calme=Math.abs(m)>1e-4?0:calme+dt;if(calme>1.5&&Math.abs(s)>1){const k=Math.exp(-dt*1.4);off*=k;etat.tan=-.05+(etat.tan+.05)*k}
  const n0=Math.sin(a),c0=Math.cos(a);
  // ce qui se trouve devant : circulation, passants, terrain pas encore chargé
  if((tV-=dt)<=0){tV=.12;let v=99;const g=gens();if(g?.devant){A.passe=tG>3.4;tI=av>0&&Math.abs(s)<.6?tI+.12:0;A.ins=tI>.4;A.att=Math.abs(s)<.6&&(!!attd||av===0&&!!croix()?.devant(p,-n0,-c0,DL,30));const d=g.devant(A)-1.1;v=Math.sqrt(2*5.5*Math.max(0,d));/* arrêté devant des passants : ils finissent par s'écarter, on repart au pas */tG=A.gens&&(Math.abs(s)<.4||A.passe)&&!K.KeyS?tG+.12:0;if(A.passe&&A.gens)v=Math.min(v,1.7)}for(let d=6;d<52;d+=6){w.set(p.x-n0*d,p.y,p.z-c0*d);if(!dans(w)){v=Math.min(v,Math.sqrt(2*3.5*Math.max(0,d-7)));break}}vMax=v;const[x,y]=local(p),r=rue(x,y),zp=ici?.s.r[0]===7;ici=r?{s:r.s,e:r.e}:null;if(ici?.s.r[0]===7&&!zp&&tZ<=0){dit('Zone piétonne : au pas.',3);tZ=25}}tZ-=dt;
  const pie=ici?.s.r[0]===7,li=ici?.s.r[3]??30,but=Math.max(pie?10:20,li)/3.6*(vite?1.6:1)*av,s0=s;
  if(fr>0){if(s>.15)s=Math.max(0,s-7*fr*dt);else s=Math.max(s-2*dt*fr,-2.4*fr)}else if(s<0)s=Math.min(0,s+4*dt);else if(av>0&&s<but)s=Math.min(but,s+(3.4-.10*s)*dt);else s=Math.max(av>0?but:0,s-(av>0?2.4:1.1)*dt);
  // la masse : l'effort monte et retombe progressivement
  {const v=(s-s0)/Math.max(dt,1e-3);ra+=(v-ra)*Math.min(1,dt*(fr>0?9:v<ra?5:3.6));const u=s0+ra*dt;if(s===0&&(Math.abs(u)<.12||u*s0<0)||s0>.15&&u<0){s=0;ra=0}else s=u}
  if(s>vMax){s=Math.max(vMax,s0-9*dt);if(s>vMax-.01)ra=Math.min(ra,0)}const dm=Math.min(.80-.03*Math.min(8,Math.abs(s)),Math.atan(EMP*4.6/Math.max(1,s*s)));dl+=(-tg*dm-dl)*Math.min(1,dt*(Math.abs(tg)>.05?3.2:5));
  // roue arrière motrice du calcul : l'avant suit le braquage
  const ro=s*Math.tan(dl)/EMP,n=Math.max(1,Math.ceil(Math.abs(s)*dt/.10)),t=dt/n;let choc=0;const ax=p.x,az=p.z,aa=a,ay=p.y;
  for(let i=0;i<n;i++){const h=EMP/2,bx=p.x+Math.sin(a)*h,bz=p.z+Math.cos(a)*h;a+=ro*t;p.x=bx-Math.sin(a)*(h+s*t);p.z=bz-Math.cos(a)*(h+s*t);const d=heurte(p,a);if(d>1e-4){p.x+=r_.x;p.z+=r_.z;a+=lim(tour,-.02,.02);choc+=d}}
  carrosseries();
  // la chaussée : la voiture glisse le long du bord des rues qui lui sont ouvertes
  {const[x,y]=local(p),r=rue(x,y);if(r&&r.e>0){const q=M(x+(r.x-x)/r.d*r.e,y+(r.y-y)/r.d*r.e,0),dx=q.x-p.x,dz=q.z-p.z,ou=-(dx*-Math.sin(a)+dz*-Math.cos(a))/(Math.hypot(dx,dz)||1);p.x=q.x;p.z=q.z;if(ou>.5*Math.sign(s||1)&&Math.abs(s)>.4){s*=Math.exp(-dt*9*Math.abs(ou));if(tT<=0){dit('La voiture ne peut pas aller plus loin ici.',4);tT=9}}}else if(!r){p.set(ax,ay,az);a=aa;s=0}}tT-=dt;
  // marches, talus, bord du terrain
  {const n=Math.sin(a),c=Math.cos(a),k=s<0?1:-1,h=sous(p.x+n*k*1.9,p.y+1.05,p.z+c*k*1.9),e=h===null?9:h-p.y;if(Math.abs(e)>.62&&Math.abs(s)>0||!dans(p)){p.set(ax,ay,az);a=aa;s=0}}
  if(choc>0){const v=((p.x-ax)*-Math.sin(a)+(p.z-az)*-Math.cos(a))/dt;if(Math.abs(v)<Math.abs(s)*.93)s+=(v-s)*Math.min(1,dt*14)}
  // coincée : on accélère, rien ne gêne devant, et elle ne bouge plus ; on la remet dans la rue
  if((av>.3||fr>.3)&&vMax>2&&!A.gens){if(Math.hypot(p.x-cx,p.z-cz)>.6){cx=p.x;cz=p.z;cT=0}else if((cT+=dt)>3){cT=0;const[x,y]=local(p),ici_=k=>{const u=V(-Math.sin(a)*k,0,-Math.cos(a)*k);return gare(x,y,p.y+1.5,u)??gare(x,y,p.y+6,u)};let g=ici_(1);/* rue sans issue : demi-tour */if(!g||g.loin||g.P.distanceTo(p)<2.5)g=ici_(-1)??g;if(g&&!g.loin&&g.d<25){depart();pose(g.P,g.an,true);dit('Voiture remise dans la rue.',3);return}}}else cT=0
  assiette(Math.min(1,dt*9));y0+=(p.y-y0)*Math.min(1,dt*(Math.abs(p.y-y0)>.6?60:15));acc+=((s-s0)/Math.max(dt,1e-3)-acc)*Math.min(1,dt*5);A.ro+=s*dt/.305;
  sens(dt);moteur(Math.abs(s),av,true,eau());vr+=((calme>.4?-dl*.42*Math.min(1,Math.abs(s)/4):0)-vr)*Math.min(1,dt*2.6);/* ressorts : la caisse plonge, revient et se pose */for(const[q,c,w]of[[tq,lim(acc*.0052,-.034,.024),8.5],[rq,lim(s*s*Math.tan(dl)/EMP*.0052,-.034,.034),7.5]]){const h=Math.min(dt,.034);q[1]+=((c-q[0])*w*w-q[1]*2*.42*w)*h;q[0]+=q[1]*h}if(K.Space&&tk<=0)klaxon();tk=Math.max(0,tk-dt);pied.copy(p);bon.copy(p);publie();
  const ea=eau();essuie=ea>.25?essuie+dt*(ea>.6?4.6:3.2):essuie%(Math.PI*2)>.05?Math.min(Math.ceil(essuie/(Math.PI*2))*Math.PI*2,essuie+dt*4):0;for(const e of H.EG)e.rotation.z=-1.46+(1-Math.cos(essuie))*.80;
  tE+=dt;if(tE>.14){tE=0;compteur(li);plan();signal()}etat.lac=a+off+vr;lacP=etat.lac;camera()}
 function camera(){const d=douce.matches,v=Math.abs(s),t=temps(),br=d?0:(Math.sin(t*37)*.6+Math.sin(t*23.7)*.4)*.0011*Math.min(1,v/9);H.G.position.set(p.x,y0+br*.6,p.z);H.G.rotation.set(pen+(d?0:tq[0]),a,rou+(d?0:rq[0]));H.Vo.rotation.z=dl*5.2;H.G.updateMatrixWorld();o.copy(OEIL);o.y+=br;o.x+=Math.sin(off)*-.05;if(!d){o.z+=lim(acc*.009,-.055,.035);o.x+=lim(rq[0]*-1.3,-.045,.045)}cam.position.copy(o.applyMatrix4(H.G.matrixWorld));cam.rotation.set(lim(etat.tan+pen*Math.cos(off),-1.45,1.45),etat.lac,(rou+H.G.rotation.z)*.5*Math.cos(off));const k=.75+.55*(1-nuit());H.cp.m.material.color.setScalar(k);H.gp.m.material.color.setScalar(k);H.MI.color.setScalar(.85-.8*nuit())}
 // contact avec les autres voitures : on s'arrête et l'on se décale, sans les traverser
 function carrosseries(){const g=gens();if(!g)return;const n=Math.sin(a),c=Math.cos(a);const f=(x,y,z,an,W,L)=>{const dx=x-p.x,dz=z-p.z;if(dx*dx+dz*dz>30||Math.abs(y-p.y)>2)return;const sn=Math.sin(an),cs=Math.cos(an);for(const[l,e]of Ci){const px=p.x+c*l+n*e,pz=p.z-n*l+c*e,ux=px-x,uz=pz-z,F=ux*sn+uz*cs,G=ux*cs-uz*sn,mf=L/2+.42,mg=W/2+.42;if(Math.abs(F)>=mf||Math.abs(G)>=mg)continue;const kf=mf-Math.abs(F),kg=mg-Math.abs(G);if(kg<kf){const q=Math.sign(G||1)*kg;p.x+=q*cs;p.z-=q*sn;s*=.96}else{const q=Math.sign(F||1)*kf;p.x+=q*sn;p.z+=q*cs;s*=.5}return}};
  for(const v of g.VO)if(v.vu)f(v.x,v.y,v.z,v.a,g.DIM[v.t][0],g.DIM[v.t][1]);for(const v of g.PK)if(v.r<=.93&&Math.abs(v.x-p.x)<6)f(v.x,v.y,v.z,v.a,g.DIM[v.t][0],g.DIM[v.t][1])}
 // nom de la rue, sens interdit
 function sens(dt){const r=ici?.s?.r;if(!r)return;const n=J.noms[r[4]];if(n&&n!==nomR){sec+=dt;if(sec>.5){nomR=n;sec=0;$('#lieu').textContent=n}}else sec=0;const q=ici.s,e=M(q.c,q.d,0).sub(M(q.a,q.b,0)),k=(e.x*-Math.sin(a)+e.z*-Math.cos(a))/(e.length()||1)*Math.sign(s);tS=r[1]&&k<-.8&&Math.abs(s)>2.5?tS+dt:Math.max(-12,Math.min(0,tS)-0);if(tS>1.6){dit('Vous roulez à contresens.',4);tS=-1e9;setTimeout(()=>tS=0,15e3)}}
 // feu, stop ou cédez-le-passage devant soi : pastille à l'écran, avec le temps restant
 function signal(){const c=croix();if(!c)return;const f=c.devant(p,-Math.sin(a),-Math.cos(a),DL,70);
  if(der&&der!==f?.f){const u=(p.x-der.x)*der.dx+(p.z-der.z)*der.dz+DL;if(u>-.5&&u<9&&s>1){if(der.k===0&&memF.startsWith('r'))dit('Le feu était rouge.',4);else if(der.k===1&&lent>1.4)dit('Au stop, il faut marquer l’arrêt.',4)}lent=99}
  if(f?.f!==der)lent=99;if(f&&f.d<9)lent=Math.min(lent,Math.abs(s));der=f?.f??null;let k='';attd=false;if(f){if(f.f.k===0){const e=c.etat(f.f);attd=e.c!=='v';k=e.c+'|'+NOM[e.c]+' '+Math.ceil(e.r)+' s'}else k=(f.f.k===1?'s|Stop ':'c|Cédez le passage ')+Math.max(0,Math.round(f.d/5)*5)+' m'}
  if(k===memF)return;memF=k;PA.hidden=!k;if(k){PA.dataset.c=k[0];PA.lastChild.textContent=k.slice(2)}}
 // ---------- écrans
 let mem='';const PO='"Segoe UI",system-ui,sans-serif';function compteur(li){const v=Math.round(Math.abs(s)*3.6),k=v+'|'+li+'|'+(s<-.05);if(k===mem)return;mem=k;const{x,w,h,t}=H.cp;x.fillStyle='#07090b';x.fillRect(0,0,w,h);x.textAlign='right';x.textBaseline='middle';x.fillStyle='#f4efe4';x.font=`600 96px ${PO}`;x.fillText(v,222,68);x.textAlign='left';x.font=`400 27px ${PO}`;x.fillStyle='#b9b2a2';x.fillText('km/h',234,92);x.fillStyle=s<-.05?'#f7b347':'#5d625f';x.font=`600 34px ${PO}`;x.fillText(s<-.05?'R':'D',22,68);x.beginPath();x.arc(340,48,29,0,7);x.fillStyle='#fff';x.fill();x.lineWidth=8;x.strokeStyle='#c4161c';x.stroke();x.fillStyle='#111';x.textAlign='center';x.font=`700 29px ${PO}`;x.fillText(li,340,50);t.needsUpdate=true}
 const LAR=[13,11,9,7,6,5,2.5],COU=['#f0b44c','#e9c983','#cfc8b8','#a9a698','#8f8d83','#7c7a72','#4b4d4b'];
 function plan(){const{x,w,h,t}=H.gp,[X,Y]=local(p),e=1.15,D=M(0,1,0).sub(M(0,0,0)),b=a-Math.atan2(-D.x,-D.z);x.setTransform(1,0,0,1,0,0);x.fillStyle='#14191b';x.fillRect(0,0,w,h);x.translate(w/2,h*.66);x.rotate(b);x.scale(e,-e);x.lineCap='round';const vu=new Set(),I=Math.floor(X/40)+1e3,Jy=Math.floor(Y/40)+1e3;for(let i=-5;i<=5;i++)for(let j=-5;j<=5;j++)for(const s of C.get(cle(I+i,Jy+j))??VIDE)vu.add(s);
  for(let c=6;c>=0;c--){x.beginPath();for(const s of vu)if(s.r[0]===c){x.moveTo(s.a-X,s.b-Y);x.lineTo(s.c-X,s.d-Y)}x.lineWidth=LAR[c]*.62;x.strokeStyle=COU[c];x.stroke()}
  x.setTransform(1,0,0,1,w/2,h*.66);x.beginPath();x.moveTo(0,-15);x.lineTo(11,12);x.lineTo(0,6);x.lineTo(-11,12);x.closePath();x.fillStyle='#fff';x.strokeStyle='#14191b';x.lineWidth=5;x.stroke();x.fill();x.setTransform(1,0,0,1,0,0);if(nomR){x.fillStyle='#07090bd9';x.fillRect(0,h-36,w,36);x.fillStyle='#f4efe4';x.font=`500 22px ${PO}`;x.textAlign='center';x.textBaseline='middle';x.fillText(nomR,w/2,h-17,w-20)}t.needsUpdate=true}
 // ---------- commandes
 bt.onclick=()=>{if(bord&&etat.maq)mode(false);else bord?descend():monte();cv.focus()};
 addEventListener('keydown',e=>{if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||etat.maq||etat.film||e.target.matches('input,dialog *'))return;if(e.code==='KeyR'&&!document.body.classList.contains('bord')&&!e.target.matches('button,a')){bord?descend():monte()}else if(e.code==='KeyE'&&bord){e.stopImmediatePropagation();e.preventDefault();descend()}else if(e.code==='KeyF'&&bord){e.stopImmediatePropagation()}},{capture:true});
 bouton();
 return{H,roule,monte,descend,gare,pose,heurte,A,rue,get bord(){return bord},get p(){return p},get v(){return s},set v(x){s=x},get a(){return a},set a(x){a=x;etat.lac=a+off+vr;lacP=etat.lac},get nom(){return nomR},get vMax(){return vMax},J,
  /** à chaque image, au volant ou non */
  suit(){dtr=pT===null?0:Math.min(.05,temps()-pT);pT=temps();glisse();H.G.visible=bord&&!etat.maq&&!etat.film;if(bord&&(etat.maq||etat.film))moteur(0,0,false);if(bord&&selle()){bord=false;H.G.visible=false;bouton()}publie()},
  /** après un saut vers un autre lieu : la voiture suit s'il y a une rue tout près */
  saute(){if(!bord)return;const[x,y]=local(pied),g=gare(x,y,pied.y+6,V(-Math.sin(etat.lac),0,-Math.cos(etat.lac)));if(g&&!g.loin&&g.d<70)pose(g.P,g.an);else{bord=la=false;H.G.visible=false;bouton();publie();dit('Pas de rue ouverte aux voitures ici : vous continuez à pied.')}},
  pied(){if(!bord)return false;if(etat.maq)mode(false);descend();return true},bouton}}
