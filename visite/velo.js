// Vélo de ville entièrement construit en géométrie : cadre, roues à rayons, guidon, sonnette et panier d'osier tressé.
// Repère du vélo : origine au sol entre les roues, avant vers -z.
import * as T from 'three';
const V=(x,y,z)=>new T.Vector3(x,y,z);
function fond(L){ // réunit des géométries indexées en une seule
 let n=0,m=0;for(const g of L){n+=g.attributes.position.count;m+=g.index.count}
 const P=new Float32Array(n*3),N=new Float32Array(n*3),I=new Uint32Array(m);let a=0,b=0;
 for(const g of L){P.set(g.attributes.position.array,a*3);N.set(g.attributes.normal.array,a*3);for(let i=0;i<g.index.count;i++)I[b+i]=g.index.array[i]+a;a+=g.attributes.position.count;b+=g.index.count;g.dispose()}
 const r=new T.BufferGeometry();r.setAttribute('position',new T.BufferAttribute(P,3));r.setAttribute('normal',new T.BufferAttribute(N,3));r.setIndex(new T.BufferAttribute(I,1));return r}
const tube=(p,r,s=8,n=0,ferme=false)=>new T.TubeGeometry(new T.CatmullRomCurve3(p,ferme,'centripetal'),n||Math.max(2,(p.length-1)*6),r,s,ferme);
function barre(a,b,r,r2=r,s=10){const d=b.clone().sub(a),g=new T.CylinderGeometry(r2,r,d.length(),s,1);g.applyQuaternion(new T.Quaternion().setFromUnitVectors(V(0,1,0),d.clone().normalize()));g.translate(...a.clone().add(b).multiplyScalar(.5).toArray());return g}
const boule=(c,r,sx=1,sy=1,sz=1)=>{const g=new T.SphereGeometry(r,18,12);g.scale(sx,sy,sz);g.translate(...c.toArray());return g};
export function velo(){
 const mat=(c,r,m=0,x={})=>new T.MeshPhysicalMaterial({color:c,roughness:r,metalness:m,envMapIntensity:1,...x});
 const EM=mat(0x17382b,.34,0,{clearcoat:.8,clearcoatRoughness:.15}),CH=mat(0xc9ccd0,.22,1),PN=mat(0x17171a,.85),CU=mat(0x5d3219,.6),OS=mat(0xb07a3c,.78),NO=mat(0x0c0c0d,.6),CR=mat(0xd9ceb4,.7),LA=mat(0xb98a35,.25,1);
 const g=new T.Group();g.name='velo';const met=(L,m,p=g)=>{const o=new T.Mesh(fond(L),m);o.receiveShadow=true;o.castShadow=false;p.add(o);return o};
 const R=.34,AV=V(0,R,-.55),AR=V(0,R,.55),th=T.MathUtils.degToRad(20),axe=h=>V(0,h,AV.z+(h-R)*Math.tan(th));
 // --- roue
 const roue=()=>{const w=new T.Group(),q=[new T.TorusGeometry(R-.02,.021,12,56)],j=[new T.TorusGeometry(R-.045,.0115,8,48)],f=[new T.TorusGeometry(R-.012,.0135,8,56)];const s=[barre(V(0,0,-.05),V(0,0,.05),.018),barre(V(0,0,-.045),V(0,0,-.038),.03),barre(V(0,0,.038),V(0,0,.045),.03)];
  for(let i=0;i<28;i++){const a=i/28*Math.PI*2,b=a+(i%4<2?1:-1)*.9,c=i%2?.035:-.035;s.push(barre(V(Math.cos(b)*.026,Math.sin(b)*.026,c),V(Math.cos(a)*(R-.05),Math.sin(a)*(R-.05),0),.0011,.0011,4))}
  met(q,CR,w);met(f,PN,w);met([...j,...s],CH,w);const o=new T.Group();o.rotation.y=Math.PI/2;o.add(w);o.tourne=w;return o};
 // --- cadre col de cygne
 const sel=V(0,.86,.30),ped=V(0,.29,.12);
 met([tube([axe(.86),V(0,.66,-.24),V(0,.42,-.06),ped],.019),tube([axe(.79),V(0,.56,-.26),V(0,.34,-.08),ped],.016),barre(ped,V(0,.74,.265),.017),barre(axe(.76),axe(.93),.023),
  ...[-1,1].flatMap(s=>[tube([V(0,.70,.255),V(s*.045,.60,.33),V(s*.058,R,.55)],.0085),tube([ped,V(s*.05,.30,.25),V(s*.058,R,.55)],.0095)])],EM);
 met([barre(V(0,.72,.258),sel,.0135),barre(V(-.075,R,.55),V(.075,R,.55),.009),barre(V(-.07,.29,.12),V(.07,.29,.12),.02),barre(V(.05,.32,.24),V(.16,.02,.30),.008)],CH);
 // garde-boue arrière et avant : bande bombée
 const gb=(c,a0,a1)=>{const P=[],N=[],I=[],n=26,k=6,r=R+.028;for(let i=0;i<=n;i++){const a=a0+(a1-a0)*i/n;for(let j=0;j<=k;j++){const u=(j/k-.5)*2,x=u*.031,e=r-u*u*.012;P.push(x,c.y+Math.sin(a)*e,c.z+Math.cos(a)*e);N.push(u*.5,Math.sin(a),Math.cos(a))}}for(let i=0;i<n;i++)for(let j=0;j<k;j++){const q=i*(k+1)+j;I.push(q,q+1,q+k+1,q+1,q+k+2,q+k+1)}const o=new T.BufferGeometry();o.setAttribute('position',new T.Float32BufferAttribute(P,3));o.setAttribute('normal',new T.Float32BufferAttribute(N,3));o.setIndex(I);return o};
 EM.side=T.DoubleSide;met([gb(AR,-.25,2.45)],EM);
 // selle cuir et ressorts
 {const s=new T.SphereGeometry(1,24,14),p=s.attributes.position;for(let i=0;i<p.count;i++){let x=p.getX(i),y=p.getY(i),z=p.getZ(i);const w=T.MathUtils.lerp(.026,.088,T.MathUtils.smoothstep(z,-.7,.75));p.setXYZ(i,x*w,y>0?y*.036:y*.018-Math.abs(x)*.02,z*.135)}s.translate(0,.90,.31);s.computeVertexNormals();met([s],CU)}
 // porte-bagages
 met([...[-1,1].flatMap(s=>[barre(V(s*.055,.735,.36),V(s*.055,.735,.82),.006),barre(V(s*.055,.735,.70),V(s*.06,R,.56),.005)]),...[.42,.54,.66,.80].map(z=>barre(V(-.055,.735,z),V(.055,.735,z),.005))],CH);
 met([boule(V(0,.70,.90),.026,1,1,.5)],mat(0x8c1412,.3,0,{emissive:0x5a0605}));
 // pédalier
 const pd=new T.Group();pd.position.copy(ped);g.add(pd);{const c=new T.TorusGeometry(.082,.007,6,36);c.rotateY(Math.PI/2);c.translate(.055,0,0);met([c,barre(V(.075,0,0),V(.085,.165,0),.009),barre(V(-.075,0,0),V(-.085,-.165,0),.009)],CH,pd)}
 const pe=[[.13,.165],[-.13,-.165]].map(([x,y])=>{const b=new T.BoxGeometry(.09,.022,.07);const m=new T.Mesh(b,PN);m.position.set(x,y,0);pd.add(m);return m});
 // carter de chaîne
 {const a=[];for(const[y,z,r]of[[.29,.12,.10],[R,.55,.055]]){const c=new T.CylinderGeometry(r,r,.012,28);c.rotateZ(Math.PI/2);c.translate(.062,y,z);a.push(c)}const b=new T.BoxGeometry(.012,.12,.44);b.rotateX(-.115);b.translate(.062,.318,.335);a.push(b);met(a,EM)}
 const rr=roue();rr.position.copy(AR);g.add(rr);
 // --- direction : tout ce qui tourne avec le guidon
 const A=new T.Group(),D=new T.Group(),C=new T.Group();A.position.copy(AV);A.rotation.x=th;A.updateMatrix();A.add(D);D.add(C);C.matrixAutoUpdate=false;C.matrix.copy(A.matrix).invert();g.add(A);
 const rv=roue();rv.position.copy(AV);C.add(rv);met([gb(AV,1.0,3.3)],EM,C);
 met([barre(axe(.70).add(V(0,0,0)),axe(.95),.0155),...[-1,1].map(s=>tube([axe(.72).add(V(s*.02,0,0)),V(s*.048,.66,axe(.66).z-.004),V(s*.052,.5,axe(.5).z-.012),V(s*.052,R,AV.z)],.0115)),barre(axe(.72).add(V(-.04,0,0)),axe(.72).add(V(.04,0,0)),.018)],EM,C);
 const po=axe(.94),cen=V(0,1.115,-.335);
 const cote=s=>[V(s*.045,1.118,-.34),V(s*.11,1.135,-.355),V(s*.20,1.145,-.335),V(s*.262,1.128,-.26),V(s*.282,1.11,-.16),V(s*.288,1.10,-.07)];
 met([barre(po,axe(1.07),.012),tube([axe(1.05),V(0,1.105,-.30),cen],.013),barre(V(-.028,1.116,-.336),V(.028,1.116,-.336),.019),tube([...cote(-1).reverse(),...cote(1)],.0112,12,90),
  ...[-1,1].flatMap(s=>[tube([V(s*.268,1.112,-.235),V(s*.255,1.095,-.215),V(s*.262,1.072,-.15),V(s*.272,1.064,-.075)],.0048,6),barre(V(s*.264,1.128,-.262),V(s*.262,1.10,-.235),.0085)])],CH,C);
 met([-1,1].flatMap(s=>[tube([V(s*.2815,1.111,-.165),V(s*.2865,1.103,-.10),V(s*.289,1.099,-.055)],.0168,14),boule(V(s*.289,1.099,-.054),.0185),...[0,1,2,3,4,5].map(i=>{const t=i/5,c=V(s*(.2815+.0068*t),1.111-.011*t,-.158+.09*t),k=new T.TorusGeometry(.0168,.0016,5,16);k.translate(...c.toArray());return k})]),CU,C);
 // câbles
 met([-1,1].map(s=>tube([V(s*.262,1.10,-.24),V(s*.20,1.10,-.42),V(s*.07,1.04,-.43),V(s*.02,.90,axe(.9).z-.03)],.0028,5)),NO,C);
 // sonnette de laiton
 const cl=new T.Group();cl.position.set(.135,1.158,-.342);C.add(cl);{const d=new T.SphereGeometry(.027,24,10,0,7,0,Math.PI/2);d.scale(1,.82,1);met([d,boule(V(0,.0235,0),.0045)],LA,cl);met([barre(V(0,-.022,0),V(0,0,0),.009),tube([V(.006,-.006,.02),V(.022,-.006,.036),V(.034,-.004,.036)],.0032,6)],CH,cl)}
 // phare
 met([boule(V(0,.80,axe(.8).z-.075),.036,1,1,.9),barre(axe(.8),V(0,.80,axe(.8).z-.06),.006)],CH,C);met([boule(V(0,.80,axe(.8).z-.088),.029,1,1,.75)],mat(0xfff3d0,.1,0,{emissive:0x3a3018}),C);
 // --- panier d'osier : brins horizontaux qui passent devant puis derrière les montants
 {const n=30,Y0=.835,Y1=1.035,cz=-.555,sup=(a,h)=>{const e=.62,c=Math.cos(a),s=Math.sin(a),w=T.MathUtils.lerp(.135,.178,h),d=T.MathUtils.lerp(.095,.128,h);return[Math.sign(c)*Math.abs(c)**e*w,Math.sign(s)*Math.abs(s)**e*d]};
  const L=[],nr=13;for(let r=0;r<nr;r++){const h=(r+.5)/nr,q=[];for(let i=0;i<n*2;i++){const a=i/(n*2)*Math.PI*2,[x,z]=sup(a,h),o=(i%2?0:((i/2+r)%2?1:-1))*.0062,l=Math.hypot(x,z);q.push(V(x+x/l*o,Y0+(Y1-Y0)*h,cz+z+z/l*o))}L.push(tube(q,.0058,5,n*4,true))}
  for(let i=0;i<n;i++){const a=i/n*Math.PI*2,[x,z]=sup(a,0),[X,Z]=sup(a,1);L.push(barre(V(x,Y0,cz+z),V(X,Y1,cz+Z),.0042,.0042,5))}
  for(const f of[0,Math.PI]){const q=[];for(let i=0;i<120;i++){const a=i/120*Math.PI*2,[x,z]=sup(a,1.03),t=i/120*Math.PI*2*26+f,l=Math.hypot(x,z);q.push(V(x+x/l*Math.cos(t)*.0065,Y1+.004+Math.sin(t)*.0065,cz+z+z/l*Math.cos(t)*.0065))}L.push(tube(q,.0072,5,360,true))}
  met(L,OS,C);const b=new T.BoxGeometry(.25,.008,.17);b.translate(0,Y0,cz);met([b],mat(0x6d4720,.9),C);
  met([-1,1].flatMap(s=>[tube([V(s*.07,1.02,-.425),V(s*.07,1.075,-.405),V(s*.07,1.128,-.348)],.007,8),barre(V(s*.07,.95,-.436),V(s*.07,1.03,-.428),.0085)]),CU,C)}
 // ombre douce portée au sol
 const cv=document.createElement('canvas');cv.width=64;cv.height=128;const c=cv.getContext('2d');c.scale(1,2);const d=c.createRadialGradient(32,32,2,32,32,31);d.addColorStop(0,'rgba(0,0,0,.62)');d.addColorStop(.45,'rgba(0,0,0,.36)');d.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=d;c.fillRect(0,0,64,64);
 const om=new T.Mesh(new T.PlaneGeometry(.62,2.0).rotateX(-Math.PI/2),new T.MeshBasicMaterial({map:new T.CanvasTexture(cv),transparent:true,depthWrite:false,fog:false,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-6}));om.position.y=.025;om.renderOrder=2;const G=new T.Group();G.add(g,om);G.rotation.order='YXZ';
 return{G,corps:g,ombre:om,tourne(a,b){rv.tourne.rotation.z-=a/R;rr.tourne.rotation.z-=a/R;pd.rotation.x-=b;for(const p of pe)p.rotation.x+=b},dirige(a){D.rotation.y=a},tinte(t){cl.rotation.z=t}}}
