// Mobilier de rue vu de près : formes construites par calcul, sans marque. Remplace, à l'affichage, les pièces simples de pieces.glb (mêmes places, mêmes encombrements).
// Repère d'une pièce : x = avant, y = haut, origine au sol.
import * as T from 'three';
const FO=[.07,.08,.08],VE=[.05,.13,.09],VERRE=[1,.90,.66],PNEU=[.02,.02,.022];
export class Piece{
 constructor(){this.P=[];this.C=[]}
 tri(a,b,c,k){this.P.push(...a,...b,...c);for(let i=0;i<3;i++)this.C.push(k[0]*255,k[1]*255,k[2]*255,255)}
 quad(a,b,c,d,k){this.tri(a,b,c,k);this.tri(a,c,d,k)}
 /** contours successifs de même nombre de points, fermés aux deux bouts */
 peau(A,k,bas=true,haut=true){const n=A[0].length;for(let i=0;i<A.length-1;i++)for(let j=0;j<n;j++){const q=(j+1)%n;this.quad(A[i][j],A[i][q],A[i+1][q],A[i+1][j],k)}
  for(const[R,o]of[[A[0],bas],[A.at(-1),haut]]){if(!o)continue;const c=[0,1,2].map(e=>R.reduce((s,p)=>s+p[e],0)/n);for(let j=0;j<n;j++)this.tri(c,R[j],R[(j+1)%n],k)}return this}
 /** solide de révolution autour de (cx,cz) ; prof : [rayon, hauteur] */
 tour(prof,n,k,cx=0,cz=0,a0=0){return this.peau(prof.map(([r,y])=>Array.from({length:n},(_,i)=>{const a=a0+i/n*Math.PI*2;return[cx+r*Math.cos(a),y,cz+r*Math.sin(a)]})),k)}
 /** tube le long d'un chemin */
 tube(L,r,n,k){const V=L.map(p=>new T.Vector3(...p)),A=[];let u=null;for(let i=0;i<V.length;i++){const t=V[Math.min(i+1,V.length-1)].clone().sub(V[Math.max(0,i-1)]).normalize();if(!u){u=Math.abs(t.y)>.8?new T.Vector3(1,0,0):new T.Vector3(0,1,0)}u=u.clone().sub(t.clone().multiplyScalar(u.dot(t))).normalize();const w=t.clone().cross(u),R=Array.isArray(r)?r[i]:r;A.push(Array.from({length:n},(_,j)=>{const a=j/n*Math.PI*2;return V[i].clone().addScaledVector(u,R*Math.cos(a)).addScaledVector(w,R*Math.sin(a)).toArray()}))}return this.peau(A,k)}
 /** pavé aux arêtes verticales abattues, éventuellement évasé : [y, largeur x, largeur z, décalage x] */
 caisse(E,b,k,cz=0){return this.peau(E.map(([y,w,d,dx=0])=>{const a=w/2,c=d/2,q=Math.min(b,a*.9,c*.9);return[[a,-c+q],[a,c-q],[a-q*.3,c-q*.3],[a-q,c],[-a+q,c],[-a+q*.3,c-q*.3],[-a,c-q],[-a,-c+q],[-a+q*.3,-c+q*.3],[-a+q,-c],[a-q,-c],[a-q*.3,-c+q*.3]].map(([x,z])=>[x+dx,y,z+cz])}),k)}
 boite(x,y,z,w,h,d,k){const X=[x-w/2,x+w/2],Y=[y-h/2,y+h/2],Z=[z-d/2,z+d/2];return this.peau(Y.map(v=>[[X[0],v,Z[0]],[X[1],v,Z[0]],[X[1],v,Z[1]],[X[0],v,Z[1]]]),k)}
 fin(){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(this.P),3));g.setAttribute('color',new T.BufferAttribute(Uint8Array.from(this.C,Math.round),4,true));g.computeVertexNormals();return g}}
const arc=(cx,cy,r,a,b,n,f)=>Array.from({length:n+1},(_,i)=>{const t=a+(b-a)*i/n;return f(cx+r*Math.cos(t),cy+r*Math.sin(t))});
/** lanterne à quatre pans : verre, montants, chapeau et fleuron ; y = bas du verre */
function tete(p,y,x,s=1,k=VE){const q=Math.PI/4,c=(r,h)=>Array.from({length:4},(_,i)=>[x+r*s*Math.cos(q+i*Math.PI/2),y+h*s,r*s*Math.sin(q+i*Math.PI/2)]);
 p.tour([[.03*s,y-.07*s],[.07*s,y-.04*s],[.15*s,y-.01*s],[.15*s,y+.02*s]],4,k,x,0,q);p.peau([c(.125,.02),c(.20,.40)],VERRE,false,false);
 for(let i=0;i<4;i++){p.tube([c(.132,.01)[i],c(.208,.41)[i]],.011*s,4,k);p.tube([c(.20,.40)[i],c(.20,.40)[(i+1)%4]],.012*s,4,k);const a=c(.166,.21)[i],b=c(.166,.21)[(i+1)%4];p.tube([a,b],.005*s,3,k)}
 p.peau([c(.245,.40),c(.25,.425),c(.17,.52),c(.10,.57),c(.085,.63)],k);p.tour([[.10*s,y+.63*s],[.10*s,y+.65*s],[.03*s,y+.70*s],[.045*s,y+.74*s],[.02*s,y+.78*s],[.001,y+.83*s]],8,k,x,0)}
const FAIT={
 conteneur(){const p=new Piece(),c=[.16,.20,.17],c2=[.125,.16,.135],v=[.10,.24,.14],v2=[.075,.19,.11];
  p.caisse([[.17,.50,.86,-.02],[.20,.54,.92,-.02],[.94,.70,1.06,0],[.96,.76,1.12,0],[1.01,.76,1.12,0]],.07,c);
  for(const z of[-.36,-.12,.12,.36])for(const s of[1,-1])p.peau([.26,.90].map(y=>{const t=(y-.2)/.74,x=s*(.27+.08*t)+(-.02+.02*t),b=.045;return[[x,y,z-b],[x+s*.018,y,z-b*.6],[x+s*.018,y,z+b*.6],[x,y,z+b]]}),c2);
  // couvercle bombé, charnière à l'arrière, poignée devant
  {const N=9,A=[];for(const z of[-.575,-.55,0,.55,.575]){const e=Math.abs(z)>.56?.02:0,R=[];for(let i=0;i<=N;i++){const t=i/N;R.push([.40-.80*t,1.03+Math.sin(Math.PI*Math.min(1,.12+.80*t))**.6*(.20-e),z])}R.push([-.40,1.00,z],[.40,1.00,z]);A.push(R)}p.peau(A,v)}
  for(const z of[-.3,0,.3])p.tube(Array.from({length:7},(_,i)=>{const t=.1+.8*i/6;return[.40-.80*t,1.036+Math.sin(Math.PI*Math.min(1,.12+.80*t))**.6*.20,z]}),.014,4,v2);
  p.tube([[-.42,1.02,-.5],[-.42,1.02,.5]],.022,6,c2);p.tube([[.39,1.02,-.34],[.435,1.045,-.32],[.435,1.045,.32],[.39,1.02,.34]],.014,5,v2);
  for(const z of[-.61,.61])p.tube([[.0,.86,z-Math.sign(z)*.07],[.0,.86,z]],.026,8,[.3,.31,.31]);
  for(const x of[-.22,.20])for(const z of[-.36,.36]){p.boite(x,.17,z,.07,.05,.07,[.3,.31,.31]);for(const e of[-.032,.032])p.boite(x+.01,.11,z+e,.045,.12,.006,[.3,.31,.31]);p.tube([[x+.02,.08,z-.022],[x+.02,.08,z+.022]],.08,12,PNEU)}
  return p.fin()},
 lanterne(){const p=new Piece();p.caisse([[-.17,.03,.10,.015],[.33,.03,.10,.015]],.02,VE);p.tube([[.02,.25,0],[.50,.25,0]],.016,6,VE);p.tube([[.03,-.12,0],[.10,-.10,0],[.22,-.02,0],[.32,.10,0],[.36,.24,0]],.011,5,VE);
  p.tube(arc(.17,.14,.055,-2.2,3.2,9,(x,y)=>[x,y,0]),.008,4,VE);p.tube([[.5,.25,0],[.5,.16,0]],.012,5,VE);
  const q=new Piece();tete(q,0,0,.72);/* la tête pend sous la potence */const d=.16-.83*.72;for(let i=0;i<q.P.length;i+=3){q.P[i]+=.5;q.P[i+1]+=d}p.P.push(...q.P);p.C.push(...q.C);return p.fin()},
 lampadaire(){const p=new Piece();p.tour([[.19,0],[.19,.07],[.165,.09],[.165,.30],[.175,.32],[.15,.36],[.10,.44]],8,VE,0,0,Math.PI/8);p.tour([[.10,.44],[.085,.50],[.072,1.05],[.10,1.09],[.10,1.14],[.065,1.19],[.05,1.30],[.038,3.40],[.07,3.44],[.07,3.48],[.04,3.52],[.055,3.60]],12,VE);
  for(let i=0;i<8;i++){const a=i*Math.PI/4;p.tube([[.084*Math.cos(a),.50,.084*Math.sin(a)],[.071*Math.cos(a),1.04,.071*Math.sin(a)]],.011,3,VE)}p.tube([[-.22,3.30,0],[.22,3.30,0]],.013,6,VE);for(const s of[-1,1])p.tour([[.001,3.275],[.024,3.30],[.001,3.325]],6,VE,s*.22,0);tete(p,3.66,0,1);return p.fin()},
 banc(){const p=new Piece(),b=[.13,.24,.15],b2=[.115,.215,.135],la=(x,y,w,h,t,k)=>{const c=Math.cos(t),s=Math.sin(t),q=.006,R=[[-w/2+q,-h/2],[w/2-q,-h/2],[w/2,-h/2+q],[w/2,h/2-q],[w/2-q,h/2],[-w/2+q,h/2],[-w/2,h/2-q],[-w/2,-h/2+q]].map(([u,v])=>[x+u*c-v*s,y+u*s+v*c]);p.peau([-.9,.9].map(z=>R.map(([X,Y])=>[X,Y,z])),k)};
  [[.17,.455,.0],[.095,.452,.02],[.02,.447,.04],[-.055,.440,.06],[-.13,.430,.09]].forEach(([x,y,t],i)=>la(x,y,.062,.028,t,i%2?b:b2));[[-.215,.56],[-.235,.645],[-.255,.73],[-.275,.815]].forEach(([x,y],i)=>la(x,y,.026,.068,.22,i%2?b2:b));
  for(const z of[-.72,.72]){p.tube([[.20,0,z],[.185,.10,z],[.15,.25,z],[.17,.40,z],[.17,.43,z]],[.022,.018,.016,.018,.016],6,FO);p.tube([[-.30,0,z],[-.26,.12,z],[-.20,.28,z],[-.19,.42,z],[-.22,.60,z],[-.285,.85,z]],[.022,.018,.017,.018,.015,.012],6,FO);p.tube([[.18,.42,z],[0,.425,z],[-.18,.405,z]],.015,5,FO);p.tube([[.17,.43,z],[.19,.56,z],[.165,.64,z],[.05,.655,z],[-.10,.645,z],[-.235,.66,z]],.014,6,FO);p.tube([[.15,.25,z],[0,.20,z],[-.21,.26,z]],.010,4,FO);for(const x of[.20,-.30])p.boite(x,.008,z,.09,.016,.07,FO)}return p.fin()},
 corbeille(){const p=new Piece(),k=[.16,.17,.16],k2=[.12,.13,.12];p.tour([[.16,.14],[.20,.16],[.225,.86]],14,k2);for(let i=0;i<20;i++){const a=i/20*Math.PI*2,c=Math.cos(a),s=Math.sin(a),u=.019;p.peau([[.222,.15],[.248,.90]].map(([r,y])=>[[r*c+s*u,y,r*s-c*u],[(r+.012)*c+s*u,y,(r+.012)*s-c*u],[(r+.012)*c-s*u,y,(r+.012)*s+c*u],[r*c-s*u,y,r*s+c*u]]),k)}
  const an=(r,y,e)=>p.tube(Array.from({length:21},(_,i)=>[r*Math.cos(i/20*Math.PI*2),y,r*Math.sin(i/20*Math.PI*2)]),e,5,k);an(.25,.905,.016);an(.236,.30,.010);p.tour([[.205,.84],[.205,.845]],14,[.01,.01,.01]);p.tour([[.13,0],[.13,.015],[.045,.03],[.04,.14]],10,FO);return p.fin()},
 borne(){const p=new Piece();p.tour([[.082,0],[.082,.09],[.072,.115],[.056,.135],[.050,.78],[.066,.80],[.070,.825],[.058,.845],[.040,.855],[.052,.880],[.064,.915],[.060,.955],[.040,.985],[.001,1.0]],14,VE);return p.fin()},
 arceau(){const p=new Piece(),c=[.45,.46,.46],r=.13;p.tube([[-.35,0,0],[-.35,.35,0],...arc(-.35+r,.80-r,r,Math.PI,Math.PI/2,6,(x,y)=>[x,y,0]),...arc(.35-r,.80-r,r,Math.PI/2,0,6,(x,y)=>[x,y,0]),[.35,.35,0],[.35,0,0]],.024,8,c);for(const x of[-.35,.35])p.tour([[.055,0],[.055,.010],[.03,.014]],10,c,x);return p.fin()},
 chaise(){const p=new Piece(),r=[.55,.40,.22],r2=[.46,.33,.18];p.caisse([[.435,.40,.40],[.445,.43,.43],[.462,.43,.43],[.470,.40,.40]],.07,r);for(const z of[-.18,.18]){p.tube([[-.19,0,z],[-.165,.44,z*.92]],.013,5,FO);p.tube([[.215,0,z],[.17,.44,z*.95],[.19,.66,z],[.225,.84,z*.86]],.013,5,FO)}
  p.tube([[.225,.84,-.155],[.232,.885,-.10],[.235,.90,0],[.232,.885,.10],[.225,.84,.155]],.013,5,FO);const N=6;p.peau([.53,.68,.86].map(y=>{const R=[],x=.178+(y-.5)*.13,w=y>.8?.13:.165;for(let i=0;i<=N;i++){const z=-w+2*w*i/N;R.push([x+.016*(1-(z/w)**2),y,z])}for(let i=N;i>=0;i--){const z=-w+2*w*i/N;R.push([x-.014+.016*(1-(z/w)**2),y,z])}return R}),r2);for(const y of[.22])p.tube([[-.178,y,-.17],[-.178,y,.17]],.008,4,FO);return p.fin()},
 table(){const p=new Piece();p.tour([[.345,.700],[.360,.706],[.360,.724],[.350,.730]],24,[.80,.77,.70]);p.tour([[.10,.69],[.03,.66],[.024,.10],[.05,.06]],10,FO);for(let i=0;i<4;i++){const a=i*Math.PI/2+Math.PI/4,c=Math.cos(a),s=Math.sin(a);p.tube([[.02*c,.09,.02*s],[.16*c,.05,.16*s],[.27*c,.018,.27*s]],[.020,.016,.013],6,FO);p.tour([[.02,0],[.02,.012]],8,FO,.27*c,.27*s)}return p.fin()},
 coffret(){const p=new Piece(),c=[.42,.44,.41],c2=[.33,.35,.33];p.boite(0,.05,0,.33,.10,.86,[.30,.30,.28]);p.caisse([[.10,.34,.88],[1.12,.34,.88]],.015,c);p.caisse([[1.12,.38,.93],[1.15,.38,.93],[1.20,.30,.90,-.02]],.015,c);p.boite(.172,.62,0,.006,.94,.010,c2);for(const z of[-.43,.43])p.boite(.172,.62,z*.97,.006,.94,.008,c2);p.boite(.18,.66,.06,.018,.10,.025,c2);for(let i=0;i<5;i++)for(const z of[-.22,.22])p.boite(.173,.96+i*.022,z,.008,.008,.24,c2);return p.fin()}};
const COPIE=new Map();
/** pièce détaillée si elle existe, sinon la géométrie reçue ; les téléphones gardent les sièges simples, trop nombreux */
export function detaille(nom,geo,leger){if(!Object.hasOwn(FAIT,nom)||leger&&/^(chaise|table)$/.test(nom))return geo;if(!COPIE.has(nom))COPIE.set(nom,FAIT[nom]());return COPIE.get(nom)}
export const NOMS=Object.keys(FAIT);
