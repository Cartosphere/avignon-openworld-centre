// Platanes : tronc court et clair, charpentières ouvertes en éventail, feuillage porté par les branches.
// Position, hauteur et rayon viennent du LiDAR ; la forme des branches est générée, d'après les photos de la place.
import * as T from 'three';
/** sixième valeur : bas du houppier au-dessus d'une rue (m), ou -1 pour un arbre ôté */
const arbre=w=>w.length<7&&!(w[5]<0);export const estPlatane=w=>arbre(w)&&w[3]>11&&w[3]<32&&w[4]>3.4&&w[4]/w[3]>.2;
export const estJeune=w=>arbre(w)&&w[3]>5.2&&w[3]<=11&&w[4]>1.4&&w[4]/w[3]>.19&&w[4]/w[3]<.62;
const alea=s=>{let k=(s>>>0)%2147483646+1;return()=>(k=(k*16807)%2147483647)/2147483647};
/** retire du modèle les anciens troncs des arbres redessinés */
export function sansTroncs(g,A){const p=g.attributes.position,ix=g.index,K=new Map(),c=8,cle=(i,j)=>i*4096+j;for(const a of A){const i=Math.floor(a[0]/c),j=Math.floor(a[2]/c);for(let u=-1;u<2;u++)for(let v=-1;v<2;v++){const k=cle(i+u,j+v);K.has(k)?K.get(k).push(a):K.set(k,[a])}}
 const o=[];for(let i=0;i<ix.count;i+=3){const a=ix.getX(i),b=ix.getX(i+1),d=ix.getX(i+2),x=(p.getX(a)+p.getX(b)+p.getX(d))/3,z=(p.getZ(a)+p.getZ(b)+p.getZ(d))/3;if(!K.get(cle(Math.floor(x/c),Math.floor(z/c)))?.some(q=>Math.hypot(q[0]-x,q[2]-z)<.12+q[3]*.028))o.push(a,b,d)}g.setIndex(o)}
/** arbre moyen : flèche centrale et branches en spirale */
function jeune(w){const [X,Y,Z,h,rr]=w,r=alea(Math.abs(X*73856+Z*19349|0)+7),R=Math.min(rr,h*.5),B=[],F=[],rb=.055+h*.0095,yf=Math.min(h*.6,Math.max(1.9,h*.26,w[5]??0)),P=[],q=[],px=r()*6.28;for(let i=0;i<=6;i++){const t=i/6;P.push([X+Math.sin(t*3+px)*.10*t*h*.12,Y-.3+(h*.9+.3)*t,Z+Math.cos(t*3.4+px)*.10*t*h*.12]);q.push(rb*(i?1:1.5)*(1-t)**.8+.014)}B.push([P,q,7]);
 const n=8+(r()*4|0),a0=r()*6.28;for(let k=0;k<n;k++){const t=k/(n-1),a=a0+k*2.4,y=yf+(h*.80-yf)*t*.95,L=R*(1-.62*t*t)*(.72+r()*.3),v=(y+.3)/(h*.9+.3)*6,i=Math.min(5,v|0),f=v-i,o=P[i].map((c,e)=>c+(P[i+1][e]-c)*f),S=[],u=[],mo=.45+.5*t+r()*.3;for(let e=0;e<=3;e++){const s=e/3;S.push([o[0]+Math.cos(a+s*.25)*L*s,o[1]+L*mo*s,o[2]+Math.sin(a+s*.25)*L*s]);u.push(rb*.45*(1-t*.5)*(1-s)+.012)}B.push([S,u,4]);F.push({p:S[3],r:R*.40,b:1},{p:S[2],r:R*.40,b:.86})}
 F.push({p:[P[6][0],Y+h*.86,P[6][2]],r:R*.36,b:1.08},{p:[P[5][0],Y+h*.7,P[5][2]],r:R*.5,b:.8});return{B,F,R,yf,r}}
/** squelette : [points, rayons] par branche, et touffes {x,y,z,r} */
function squelette(w){if(estJeune(w))return jeune(w);const [X,Y,Z,h,rr]=w,r=alea(Math.abs(X*73856+Z*19349|0)+7),R=Math.min(rr,h*.46),B=[],F=[],yf=Math.min(4.4,Math.max(2.5,h*.2+r()*.7)),rb=.13+h*.0185,inc=r()*6.28,pen=r()*.35;
 const dx=Math.cos(inc)*pen,dz=Math.sin(inc)*pen,tr=[[0,-.4,0],[0,.05,0],[dx*.05,.5,dz*.05],[dx*.35,yf*.45,dz*.35],[dx*.7,yf*.8,dz*.7],[dx,yf*1.06,dz]].map(q=>[X+q[0],Y+q[1],Z+q[2]]);B.push([tr,[rb*1.75,rb*1.5,rb*1.12,rb*.98,rb*1.05,rb*.82],10]);
 const n=h<13?3:3+(r()*2.3|0),a0=r()*6.28;
 for(let k=0;k<n;k++){const a=a0+k*6.283/n+(r()-.5)*.55,ou=.50+r()*.22,ht=h*(.78+r()*.13)-yf,P=[],q=[],m=7,ph=r()*6.28,on=.18+r()*.22;
  for(let i=0;i<=m;i++){const t=i/m,e=R*ou*(1.18*t-.18*t*t*t)*(.75+.25*t),y=yf*.93+ht*(.74*t+.26*t*t),s=Math.sin(t*5+ph)*on*Math.min(1,t*3),b=a+Math.cos(t*4+ph)*.10;P.push([X+dx+Math.cos(b)*e-Math.sin(b)*s,Y+y,Z+dz+Math.sin(b)*e+Math.cos(b)*s]);q.push(rb*(.66-.10*(n-3))*(1-t)**.75+.035)}
  B.push([P,q,8]);F.push({p:P[m],r:R*.30,b:1},{p:P[m-1],r:R*.27,b:.9});
  const ns=3+(r()*2|0);for(let j=0;j<ns;j++){const t=.40+.5*(j+r()*.6)/ns,i=Math.min(m-1,t*m|0),f=t*m-i,o=P[i].map((v,e)=>v+(P[i+1][e]-v)*f),c=a+(j%2?1:-1)*(.55+r()*.9),L=R*(.62-.30*t)*(.8+r()*.45),mo=.25+r()*.75,S=[],u=[],r0=(q[i]*(1-f)+q[i+1]*f)*.62;
   for(let e=0;e<=4;e++){const v=e/4,ar=L*v;S.push([o[0]+Math.cos(c+v*.3)*ar,o[1]+L*mo*v*(1.1-.35*v),o[2]+Math.sin(c+v*.3)*ar]);u.push(r0*(1-v)**.8+.02)}
   B.push([S,u,5]);F.push({p:S[4],r:R*.27*(.8+r()*.4),b:.95},{p:S[3],r:R*.22,b:.8})}}
 return{B,F,R,yf,r}}
function tube(P,q,n,pos,nor,idx,col,Y,h,te){const b=pos.length/3,t=new T.Vector3(),u=new T.Vector3(1,0,.013).normalize(),v=new T.Vector3(),A=new T.Vector3(),C=new T.Vector3();P.forEach((p,i)=>{A.fromArray(P[Math.max(0,i-1)]);C.fromArray(P[Math.min(P.length-1,i+1)]);t.subVectors(C,A).normalize();u.addScaledVector(t,-u.dot(t)).normalize();v.crossVectors(t,u);
  for(let k=0;k<n;k++){const a=k/n*6.2832,c=Math.cos(a),s=Math.sin(a),x=u.x*c+v.x*s,y=u.y*c+v.y*s,z=u.z*c+v.z*s,g=q[i]*(n>7?1+.07*Math.sin(a*3+i*.9):1);pos.push(p[0]+x*g,p[1]+y*g,p[2]+z*g);nor.push(x,y,z);const b_=Math.min(1,Math.max(0,(p[1]-Y)/(h*.30)));col.push(te[0]*(.66+.34*b_),te[1]*(.60+.40*b_),te[2]*(.52+.48*b_));if(i){const d=b+(i-1)*n+k,e=b+(i-1)*n+(k+1)%n;idx.push(d,e,d+n,e,e+n,d+n)}}})}
/** branches regroupées par carrés de 90 m : [BufferGeometry] */
export function branches(A){const C=new Map();for(const w of A){const k=Math.floor(w[0]/90)+','+Math.floor(w[2]/90);C.has(k)?C.get(k).push(w):C.set(k,[w])}const G=[];for(const l of C.values()){const p=[],n=[],x=[],c=[];for(const w of l){const te=estJeune(w)?[.70,.63,.54]:[1,1,1];for(const [P,q,e] of (w.sq??=squelette(w)).B)tube(P,q,e,p,n,x,c,w[1],w[3],te)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(x);G.push(g)}return G}
/** brins de feuilles : [x,y,z,taille,[clarté,teinte],hauteur relative] */
export function brins(A){const O=[];for(const w of A){const {F,r}=w.sq??=squelette(w),[X,Y,Z,h]=w,col=[.86+r()*.34,.35+r()*.65],jn=estJeune(w),nt=jn?Math.round(90+w[4]*w[4]*h*2.6):Math.min(1050,210+h*42),so=F.reduce((s,f)=>s+f.r*f.r,0),yb=Y+Math.max(h*(jn?.22:.30),w[5]>0?w[5]+.3:0);
  for(const f of F){const n=Math.round(nt*f.r*f.r/so);for(let i=0;i<n;i++){const u=r()*2-1,a=r()*6.28,s=Math.sqrt(1-u*u),d=Math.cbrt(.12+.88*r()),x=f.p[0]+Math.cos(a)*s*f.r*d*1.12,z=f.p[2]+Math.sin(a)*s*f.r*d*1.12;let y=f.p[1]+u*f.r*d*.80-(d>.8&&u<0?r()*.7:0);if(y>Y+h)y=Y+h-r()*.8;if(y<yb)continue;O.push([x,y,z,.62+r()*.50,[col[0]*f.b*(.85+r()*.3),col[1]],(y-yb)/(h*.7)*2-1])}}}return O}
/** rameau de platane : feuilles palmées à cinq pointes sur une tige */
export function dessin(){const N=512,k=document.createElement('canvas');k.width=k.height=N;const x=k.getContext('2d'),r=alea(4242);const f=(px,py,l,a,v)=>{x.save();x.translate(px,py);x.rotate(a);x.fillStyle=`rgb(${28+v*.70|0},${30+v*.86|0},${8+v*.36|0})`;x.beginPath();x.moveTo(0,l*.30);for(const [b,d] of[[2.35,.62],[1.95,.42],[1.45,.92],[1.0,.50],[.62,1.0],[.30,.55],[0,1.12],[-.30,.55],[-.62,1.],[-1.0,.50],[-1.45,.92],[-1.95,.42],[-2.35,.62]])x.lineTo(Math.sin(b)*l*d,-Math.cos(b)*l*d+l*.1);x.closePath();x.fill();x.strokeStyle=`rgba(190,200,120,.35)`;x.lineWidth=1.2;x.beginPath();for(const b of[0,.62,-.62,1.45,-1.45]){x.moveTo(0,l*.25);x.lineTo(Math.sin(b)*l*.8,-Math.cos(b)*l*.8+l*.1)}x.stroke();x.restore()};
 const O=[[.40,.42,.30],[.62,.36,.26],[.58,.63,.31],[.34,.66,.22]],T_=[];for(let i=0;i<92;i++){const [a,b,c]=O[i%4],t=r()*6.28,d=Math.sqrt(r())*c;T_.push([N*(a+Math.cos(t)*d),N*(b+Math.sin(t)*d)])}
 x.strokeStyle='rgb(96,88,60)';x.lineCap='round';for(let i=0;i<4;i++){x.lineWidth=3.5;x.beginPath();x.moveTo(N*.5,N*.52);x.quadraticCurveTo(N*(.5+(r()-.5)*.2),N*(.5+(r()-.5)*.2),N*O[i][0]+(r()-.5)*90,N*O[i][1]+(r()-.5)*90);x.stroke()}
 for(const [a,b] of T_)f(Math.min(N-34,Math.max(34,a)),Math.min(N-34,Math.max(34,b)),15+r()*13,r()*6.28,95+r()*150);return k}
