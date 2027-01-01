import {Q} from './qualite.js';
// Vie de rue : passants, clients de terrasse, voitures en circulation et en stationnement. Tout est modelé ici, sans marque ni personne réelle.
import * as T from 'three';import {klaxon} from './sons.js';
import {toCreasedNormals} from 'three/addons/utils/BufferGeometryUtils.js';
const PI=Math.PI,alea=g=>()=>{g|=0;g=g+0x6D2B79F5|0;let t=Math.imul(g^g>>>15,1|g);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// ---------- maillage commun : anneaux elliptiques empilés
class Forme{
 constructor(){this.p=[];this.a=[];this.b=[];this.i=[]}
 anneaux(S,n,A,B,ferme=true){const o=this.p.length/3;for(const[y,x,z,rx,rz]of S)for(let k=0;k<n;k++){const t=k/n*2*PI;this.p.push(x+rx*Math.sin(t),y,z+rz*Math.cos(t));this.a.push(...A);this.b.push(...B)}
  for(let j=0;j<S.length-1;j++)for(let k=0;k<n;k++){const a=o+j*n+k,b=o+j*n+(k+1)%n,c=a+n,d=b+n;S[j+1][0]>S[j][0]?this.i.push(a,b,d,a,d,c):this.i.push(a,d,b,a,c,d)}
  if(ferme)for(const[j,h]of[[0,S[1][0]>S[0][0]],[S.length-1,S.at(-1)[0]<S.at(-2)[0]]]){const s=S[j],c=this.p.length/3;this.p.push(s[1],s[0],s[2]);this.a.push(...A);this.b.push(...B);for(let k=0;k<n;k++){const a=o+j*n+k,b=o+j*n+(k+1)%n;h?this.i.push(c,b,a):this.i.push(c,a,b)}}}
 boule(x,y,z,rx,ry,rz,n,m,A,B,garde){const S=[];for(let j=0;j<=m;j++){const t=-PI/2+PI*j/m;S.push([y+ry*Math.sin(t),x,z,Math.max(rx*Math.cos(t),1e-4),Math.max(rz*Math.cos(t),1e-4)])}const i0=this.i.length;this.anneaux(S,n,A,B,false);if(garde){const q=this.i.splice(i0);for(let k=0;k<q.length;k+=3){let y=0,z=0;for(let e=0;e<3;e++){y+=this.p[q[k+e]*3+1]/3;z+=this.p[q[k+e]*3+2]/3}if(garde(y,z))this.i.push(q[k],q[k+1],q[k+2])}}}
 geo(na,ta,nb,tb,pli){let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(this.p,3));g.setAttribute(na,new T.Float32BufferAttribute(this.a,ta));if(tb)g.setAttribute(nb,new T.Float32BufferAttribute(this.b,tb));g.setIndex(this.i);if(pli)g=toCreasedNormals(g,pli);else g.computeVertexNormals();return g}}
// ---------- les passants : six silhouettes imaginaires sculptées (src/passants.py), articulées dans le nuanceur. aPM = (membre, matière, pliure, creux)
function accessoires(){
 const f=new Forme(),t=(S,m,c,n=9)=>f.anneaux(S,n,[m,c],[]);
 t([[1.05,0,-.185,.130,.070],[1.10,0,-.195,.148,.085],[1.32,0,-.190,.145,.082],[1.42,0,-.170,.110,.058],[1.44,0,-.165,.06,.03]],10,7,12);
 for(const s of[-1,1])t([[1.12,s*.10,-.12,.016,.03],[1.25,s*.125,.118,.018,.014],[1.38,s*.12,.112,.018,.014],[1.462,s*.10,-.02,.018,.05]],10,7,6);
 t([[1.18,-.225,.33,.011,.011],[1.30,-.225,.33,.010,.010],[2.02,-.18,.16,.006,.006]],12,8,5);
 {const o=f.p.length/3,n=8;const R=[[2.10,.03],[2.075,.20],[2.0,.38],[1.90,.52]];for(const[y,r]of R)for(let k=0;k<n*2;k++){const a=k/n*PI,q=r*(k%2?.965:1),h=y-(k%2?.0:.0)+(r>.4&&k%2?.028:0);f.p.push(-.18+q*Math.sin(a),h,.15+q*Math.cos(a));f.a.push(12,9)}for(let j=0;j<3;j++)for(let k=0;k<n*2;k++){const a=o+j*n*2+k,b=o+j*n*2+(k+1)%(n*2),c=a+n*2,d=b+n*2;f.i.push(a,c,b,b,c,d)}for(let k=0;k<n*2-1;k++)f.i.push(o,o+k,o+k+1)}
 return f}
async function silhouettes(url){const b=await fetch(url).then(r=>r.ok?r.arrayBuffer():Promise.reject(new Error('passants.bin'))),n=new Uint32Array(b,0,1)[0],H=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,n))),o=4+n,A=accessoires(),nA=A.p.length/3,gA=new T.BufferGeometry();gA.setAttribute('position',new T.Float32BufferAttribute(A.p,3));gA.setIndex(A.i);gA.computeVertexNormals();
 const geo=e=>{const p=new Int16Array(b,o+e.p,e.n*3),no=new Int8Array(b,o+e.no,e.n*3),q=new Uint8Array(b,o+e.q,e.n*4),ix=new Uint16Array(b,o+e.i,e.t),N=e.n+nA,P=new Float32Array(N*3),No=new Float32Array(N*3),M=new Float32Array(N*4),I=new Uint32Array(e.t+A.i.length);for(let i=0;i<e.n*3;i++){P[i]=p[i]/1e4;No[i]=no[i]/127}for(let i=0;i<e.n;i++){M[i*4]=q[i*4];M[i*4+1]=q[i*4+1];M[i*4+2]=q[i*4+2]/255;M[i*4+3]=q[i*4+3]/255}P.set(A.p,e.n*3);No.set(gA.attributes.normal.array,e.n*3);for(let i=0;i<nA;i++)M.set([A.a[i*2],A.a[i*2+1],0,1],(e.n+i)*4);I.set(ix);for(let i=0;i<A.i.length;i++)I[e.t+i]=A.i[i]+e.n;
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(No,3));g.setAttribute('aPM',new T.BufferAttribute(M,4));g.setIndex(new T.BufferAttribute(I,1));return g};
 return H.map(e=>({nom:e.nom,pres:geo(e.p),loin:geo(e.l)}))}
const PIETON=`
attribute vec4 aPM;attribute vec4 iA,iCa,iCb;uniform float uPl;varying vec3 vCo,vOb,vMaC;varying vec4 vMa;varying float vPat;
vec2 ro_(vec2 q,float a){float c=cos(a),s=sin(a);return vec2(q.x*c+q.y*s,-q.x*s+q.y*c);}
float bit_(float f,float k){return mod(floor(f/k+.01),2.);}
void tour(inout vec3 p,inout vec3 n,float y,float z,float a){vec2 q=ro_(vec2(p.y-y,p.z-z),a);p.y=q.x+y;p.z=q.y+z;n.yz=ro_(n.yz,a);}
void anime(inout vec3 p,inout vec3 n){float m=aPM.x,f=iA.x,am=iA.y,as=max(iA.z,0.),rg=iA.z<-.5?iA.z+2.:0.,fl=iA.w,pl=bit_(fl,8.)*uPl,w=smoothstep(0.,1.,aPM.z);
 if((m>9.5&&m<10.5&&bit_(fl,2.)<.5)||(m>11.5&&pl<.5)){p=vec3(0.,1.2,0.);return;}
 float enf=1.-smoothstep(.70,.86,length(instanceMatrix[1].xyz));
 if(m<.5&&p.y>1.47){float hd=.10*sin(f*.13+iCb.y)*(1.-as)*(1.-min(1.,abs(rg)*2.))+rg+as*.35*sin(iCb.y*2.1),k=smoothstep(1.47,1.55,p.y);p.xz=ro_(p.xz,hd*k);n.xz=ro_(n.xz,hd*k);p=mix(p,vec3(0.,1.47,-.01)+(p-vec3(0.,1.47,-.01))*1.26,enf*k);}
 if(m>.5&&m<4.5){bool dr=mod(m,2.)<.5;float h=f+(dr?0.:3.14159),a=mix(am*.40*sin(h)+.02,.62,as),e=mix(.16+.30*am+.10*am*sin(h),1.05,as);if(dr&&pl>.5){a=.30;e=1.88;}tour(p,n,1.13,-.010,e*w);tour(p,n,1.41,-.008,a);}
 else if(m>4.5&&m<8.5){float h=f+(mod(m,2.)<.5?3.14159:0.),a=mix(am*.47*sin(h)+.03,1.47,as),k=mix(-am*.95*pow(max(cos(h),0.),1.4)-.05,-1.42,as);float wh=smoothstep(.99,.80,p.y);tour(p,n,.49,-.012,k*w);tour(p,n,.93,0.,a*wh);}
 else if(m>8.5&&m<9.5){float k=clamp((.95-p.y)/.45,0.,1.);p.z+=am*k*sign(p.z)*(.05+.13*abs(sin(f)));}
 else if(m<.5&&p.y<.92){float k=clamp((.92-p.y)/.35,0.,1.);p.z+=am*k*sign(p.z)*(.03+.17*abs(sin(f)))*smoothstep(0.,.05,abs(p.z));}
 p.y+=am*(.016*cos(2.*f)-.012)-as*.455;}
vec3 teinte_(float v){vec3 c=vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.;return pow(c,vec3(2.2));}
vec3 habit(){float c=aPM.y;return c<.5||(c>12.5&&c<13.5)?teinte_(iCa.x):c<1.5?teinte_(iCa.y):c<2.5?teinte_(iCa.z):c<3.5?teinte_(iCb.z):c<4.5?teinte_(iCa.w):c<5.5?teinte_(iCb.x):c<7.5?teinte_(iCb.w):c<8.5?vec3(.035):c<9.5?teinte_(iCb.w):c<10.5?vec3(.62,.60,.57):c<12.5?vec3(.55,.54,.51):vec3(.52,.40,.24);}`;
const PIETON_F=`
varying vec3 vCo,vOb,vMaC;varying vec4 vMa;varying float vPat;float gRp=.86;
float hp_(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float np_(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hp_(i),hp_(i+vec2(1,0)),f.x),mix(hp_(i+vec2(0,1)),hp_(i+vec2(1,1)),f.x),f.y);}
vec3 couleurP(vec3 b){float m=vMa.x,g=vMa.y,ao=vMa.z,mo=floor(g/256.+.001),fem=step(2.5,mo),s=mod(g,256.);vec3 h=vOb-vec3(0.,1.622,.010);float ax=abs(h.x),px=length(fwidth(vOb)),fin=1.-smoothstep(.0025,.009,px);vec3 c=b*mix(.38,1.,ao);if(m<.5||(m>12.5&&m<13.5))c*=.86;
 if(m<.5){gRp=.56;
  if(h.y>-.125){float av=smoothstep(.02,.06,h.z);
   c*=1.+.05*(np_(vOb.xy*90.+vOb.z*70.)-.5)*fin;c=mix(c,c*vec3(1.13,.80,.74),av*(.45*exp(-pow(length(vec2(ax-.040,h.y+.022))/.020,2.))+.55*exp(-pow(length(vec2(h.x,h.y+.024))/.014,2.))));c=mix(c,c*vec3(1.10,.80,.74),smoothstep(.074,.084,ax)*.6);
   float l=length(vec2(ax/.0255,(h.y+.0566)/(.0072+.0022*fem)));c=mix(c,c*mix(vec3(.86,.55,.52),vec3(.88,.40,.42),fem),(1.-smoothstep(.75,1.05,l))*av*.85);c*=1.-.5*av*exp(-pow((h.y+.0568)/.0013,2.))*step(ax,.024);
   float sb=h.y-(.0305+.0050*sin(clamp((ax-.012)/.040,0.,1.)*2.6)),es=mix(.0036,.0023,fem)*(1.-.55*smoothstep(.030,.052,ax));c=mix(c,vMaC*.55,av*(1.-smoothstep(es*.6,es*1.5+px,abs(sb)))*smoothstep(.009,.014,ax)*(1.-smoothstep(.046,.053,ax))*.82);
   vec2 o=vec2(ax-.0315,h.y-.0095);c*=1.-.34*av*exp(-dot(o*vec2(1.,1.5),o*vec2(1.,1.5))/.00022);float ou=1.-pow(clamp(abs(o.x)/.0148,0.,1.),2.2),hp=.0068*ou,bp=-.0052*ou,yd=min(hp-o.y,o.y-bp),oe=av*smoothstep(-.4*px,.0005+.6*px,yd)*step(abs(o.x),.0148);
   {vec2 r=vec2(h.x-sign(h.x)*.0315,o.y-.0006);float d=length(r),z=fract(s*.271);vec3 ir=z<.6?vec3(.075,.034,.015):z<.82?vec3(.09,.15,.21):vec3(.09,.11,.05);vec3 y=mix(ir*(.6+1.1*smoothstep(.002,.0052,d)),vec3(.56,.53,.51),smoothstep(.0056-.3*px,.0063+.3*px,d));y=mix(vec3(.006),y,smoothstep(.0021,.0028+.3*px,d));y*=mix(.40,1.,smoothstep(.0,.0045,hp-o.y))*mix(.65,1.,smoothstep(.0148,.0085,abs(o.x)));y+=.75*(1.-smoothstep(.0007,.0013+.3*px,length(r-vec2(.0019,.0022))));c=mix(c,y,oe);gRp=mix(gRp,.18,oe);}
   c=mix(c,vec3(.028,.018,.015),av*(1.-smoothstep(.0007+.0006*fem,.0017+.0008*fem+.5*px,abs(o.y-hp-.0004)))*step(abs(o.x),.0150)*(.62+.3*fem));c*=1.-.28*av*(1.-smoothstep(.0006,.0022+px,abs(o.y-hp-.0045)))*smoothstep(.016,.010,abs(o.x));
   float bb=(1.-fem)*step(.35,fract(s*.137))*smoothstep(-.018,-.040,h.y)*(1.-smoothstep(-.115,-.125,-h.y*-1.))*smoothstep(-.03,.02,h.z);c=mix(c,c*vec3(.66,.66,.70),bb*(.35+.3*np_(vOb.xy*900.+vOb.z*500.)*fin)*(1.-exp(-pow(l/1.1,4.))));}
  c*=1.-.35*(1.-smoothstep(.0,.055,abs(h.y+.135)))*smoothstep(.09,.0,abs(vOb.x));}
 else if(m<1.5||(m>4.5&&m<5.5)){float k=mod(floor(s/3.),9.);bool ht=m<1.5;vec2 q=vec2(abs(vOb.x)>.155?vOb.z:vOb.x,vOb.y);
  if(ht&&vPat>.5){if(k<2.){float r=smoothstep(.40,.46,abs(fract(q.y*26.)-.5));c=mix(c,mix(vec3(.012,.018,.045),vec3(.80,.79,.75),step(.25,dot(b,vec3(.33)))*-1.+1.)*mix(.38,1.,ao),r*fin);}else if(k<4.){vec2 r=abs(fract(q*vec2(15.,15.))-.5);c*=mix(1.,.62+.38*smoothstep(.18,.22,r.x),.8*fin)*mix(1.,.62+.38*smoothstep(.18,.22,r.y),.8*fin);}else if(k<5.)c*=mix(1.,.82+.36*np_(q*vec2(330.,520.)),fin);}
  c*=1.+.10*(np_(q*vec2(620.,620.))-.5)*fin;
  if(ht&&abs(mo-1.)<.5&&vOb.z>0.){float a=abs(vOb.x-.014);c*=1.-.38*fin*(1.-smoothstep(.0009,.0028,a))*step(vOb.y,1.45);float d=length(vec2(vOb.x,(fract(vOb.y*11.6)-.5)/11.6));c=mix(c,vec3(.72,.70,.66)*mix(.5,1.,step(d,.0044)),fin*(1.-smoothstep(.0050,.0062,d))*step(vOb.y,1.44));}
  if(ht&&mo<.5&&vOb.z<.02&&vOb.y<.93)c*=.86;}
 else if(m<2.5){float bl=smoothstep(.0,.05,b.b-b.r);float us=exp(-pow((vOb.y-.72)/.16,2.))+.7*exp(-pow((vOb.y-.47)/.06,2.));c*=1.+bl*(.45*us*smoothstep(.0,.06,vOb.z)+.16*(np_(vOb.xy*vec2(480.,170.))-.5)*fin);float cx=abs(abs(vOb.x)-.166);c*=1.-.25*fin*(1.-smoothstep(.0015,.004,abs(vOb.z)))*step(.1,abs(vOb.x));c*=1.-.45*fin*(1.-smoothstep(.0012,.0035,abs(vOb.x)))*step(.93,vOb.y)*step(0.,vOb.z);if(vOb.y>1.012&&vOb.y<1.05)c=mix(c,vec3(.03,.02,.015),.85);}
 else if(m<3.5){gRp=.5;c*=1.+.12*(np_(vOb.xz*160.)-.5)*fin;}
 else if(m<4.5){gRp=.46;float t=atan(h.x,h.z+.02);c*=.72+.42*np_(vec2(t*46.+h.y*24.,h.y*9.+h.z*7.))+.22*(np_(vec2(t*150.,h.y*22.))-.5)*fin;}
 else if(m<8.5){gRp=m>7.5?.35:.75;}
 else if(m>9.5&&m<10.5){gRp=.12;vec3 e=normalize(vec3(ax-.0315,h.y-.0095,h.z-.0735)+vec3(sin(s)*.0009,0.,0.));float a=acos(clamp(e.z,-1.,1.)),z=fract(s*.271);vec3 ir=z<.55?vec3(.085,.040,.018):z<.8?vec3(.10,.17,.24):vec3(.10,.13,.06);c=mix(ir*(.7+.9*smoothstep(.2,.5,a)),vec3(.60,.575,.55),smoothstep(.46,.52,a));c=mix(vec3(.006),c,smoothstep(.17,.22,a));c*=mix(.42,1.,smoothstep(.45,.05,e.y))*mix(.6,1.,smoothstep(1.2,.7,a));}
 else if(m>12.5&&m<13.5){gRp=.5;c*=vec3(.98,.95,.94);}
 return c;}`;
// ---------- la voiture : coque lofée le long de l'axe, passages de roue découpés, vitrages et feux dessinés dans le nuanceur
const TYPES=[
 {n:'citadine',L:3.98,W:1.75,R:.305,ex:[1.24,-1.27],h:[[1.99,.60],[1.955,.70],[1.62,.86],[1.02,.985],[.36,1.405],[-.10,1.475],[-1.0,1.455],[-1.45,1.375],[-1.80,1.03],[-1.93,.86],[-1.99,.56]],b:[[1.99,.58],[1.6,.82],[1.0,.93],[0,.955],[-1.2,1.0],[-1.75,1.02],[-1.99,.55]],w:[[1.99,.50],[1.93,.66],[1.72,.80],[1.2,.865],[-1.1,.875],[-1.65,.835],[-1.90,.74],[-1.99,.60]],pb:[1.02,.36],lu:[-1.44,-1.80],cu:[-1.42,-1.18],po:[-.22,.80,-1.02]},
 {n:'familiale',L:4.42,W:1.84,R:.335,ex:[1.38,-1.32],h:[[2.21,.68],[2.17,.80],[1.78,.98],[1.12,1.10],[.42,1.52],[-.05,1.605],[-1.2,1.585],[-1.70,1.50],[-2.02,1.14],[-2.14,.95],[-2.21,.62]],b:[[2.21,.66],[1.75,.94],[1.1,1.045],[0,1.07],[-1.4,1.11],[-1.95,1.12],[-2.21,.62]],w:[[2.21,.56],[2.14,.73],[1.9,.85],[1.3,.91],[-1.3,.92],[-1.85,.88],[-2.12,.78],[-2.21,.66]],pb:[1.12,.42],lu:[-1.70,-2.02],cu:[-1.72,-1.46],po:[-.20,.92,-1.10]},
 {n:'fourgon',L:4.96,W:1.95,R:.335,ex:[1.55,-1.52],h:[[2.48,.72],[2.44,.92],[2.02,1.12],[1.62,1.22],[.94,1.80],[.55,1.93],[-2.30,1.92],[-2.44,1.84],[-2.48,1.2],[-2.48,.55]],b:[[2.48,.70],[2.0,1.06],[1.55,1.16],[0,1.18],[-2.3,1.18],[-2.48,1.1]],w:[[2.48,.62],[2.40,.80],[2.1,.92],[1.5,.965],[-2.2,.975],[-2.42,.95],[-2.48,.90]],pb:[1.62,.94],lu:[-9,-9.1],cu:[.42,.46],po:[.36,1.30,-9]}];
function voiture(t,gros=1){
 const f=new Forme(),D=(P,s)=>{let k=0;while(k<P.length-2&&s<P[k+1][0])k++;const[a,b]=[P[k],P[k+1]],u=Math.min(1,Math.max(0,(s-a[0])/(b[0]-a[0])));return a[1]+(b[1]-a[1])*u},li=(P,s)=>{let r=0,q=0;for(let k=-4;k<=4;k++){const w=Math.exp(-k*k/6),x=Math.min(t.L/2,Math.max(-t.L/2,s+k*.022));r+=w*D(P,x);q+=w}return r/q};
 const S=[];for(let s=t.L/2;s>-t.L/2+.02;s-=.066*gros)S.push(s);S.push(-t.L/2);const n=19,o=0,Ra=t.R+.058;
 const sect=s=>{const w=li(t.w,s),h=li(t.h,s),b=Math.min(li(t.b,s),h-.012),yb=.19+.13*Math.max(0,Math.abs(s)/(t.L/2)-.82)/.18,c=Math.min(1,Math.max(0,(h-b)/.40)),xg=w*.93+(w*.94-.235-w*.93)*c;let ar=0;for(const e of t.ex){const d=Math.abs(s-e);if(d<Ra)ar=Math.max(ar,t.R+Math.sqrt(Ra*Ra-d*d))}
  const m=y=>Math.max(y,ar);return[[0,yb],[w*.86,m(yb)],[w*.975,m(yb+.09)],[w,m(yb+(b-yb)*.46)],[w*.99,Math.max(b-.07,ar+.02)],[w*.945,b],[xg,Math.max(b+.004,h-.075)],[xg-.085,Math.max(b+.008,h-.018)],[xg*.5,h],[0,h+.006]]};
 for(const s of S){const q=sect(s);for(let k=0;k<n;k++){const j=k<10?k:18-k,g=k<10?1:-1;f.p.push(g*q[j][0],q[j][1],s);f.a.push(s,j);f.b.push(0,0,0)}}
 for(let j=0;j<S.length-1;j++)for(let k=0;k<n-1;k++){const a=o+j*n+k,b=a+1,c=a+n,d=b+n;f.i.push(a,c,b,b,c,d)}
 for(const[j,g]of[[0,1],[S.length-1,-1]]){const a=j*n,c=f.p.length/3;f.p.push(0,(f.p[(a)*3+1]+f.p[(a+9)*3+1])/2,S[j]);f.a.push(S[j],3);f.b.push(0,0,0);for(let k=0;k<n-1;k++)g>0?f.i.push(c,a+k,a+k+1):f.i.push(c,a+k+1,a+k)}
 const wr=li(t.w,t.pb[0]-.1);for(const g of[-1,1])f.boule(g*(wr+.075),li(t.b,t.pb[0]-.2)+.085,t.pb[0]-.20,.095,.062,.042,8,5,[99,3],[0,0,0]);
 // roues : bande de roulement, flanc, jante en retrait
 for(const e of t.ex)for(const g of[-1,1]){const w=li(t.w,e),X=[w-.215,w-.205,w-.02,w-.005,w-.02,w-.045,w-.045],Q=[t.R*.6,t.R-.004,t.R,t.R-.03,t.R*.70,t.R*.67,.0],b=f.p.length/3,m=gros>1?8:20;X.forEach((x,j)=>{for(let k=0;k<m;k++){const a=k/m*2*PI;f.p.push(g*x,t.R+Q[j]*Math.cos(a),e+Q[j]*Math.sin(a));f.a.push(-99,Q[j]);f.b.push(t.R,e,1)}});for(let j=0;j<X.length-1;j++)for(let k=0;k<m;k++){const a=b+j*m+k,c=b+j*m+(k+1)%m,d=a+m,h=c+m;g>0?f.i.push(a,c,d,c,h,d):f.i.push(a,d,c,c,d,h)}}
 return f.geo('aU',2,'aR',3,.62)}
const AUTO_V=`
attribute vec2 aU;attribute vec3 aR;attribute vec4 iV;varying vec2 vU;varying vec3 vOb;varying vec4 vV;
void anime(inout vec3 p,inout vec3 n){vU=aU;vV=iV;vOb=p;if(aR.z>.5){vOb=vec3(p.x,p.y-aR.x,p.z-aR.y);float c=cos(iV.y),s=sin(iV.y);p.yz=vec2(vOb.y*c-vOb.z*s,vOb.y*s+vOb.z*c)+aR.xy;n.yz=vec2(n.y*c-n.z*s,n.y*s+n.z*c);}}`;
const AUTO_F=`
varying vec2 vU;varying vec3 vOb;varying vec4 vV;uniform vec4 uG,uK;uniform vec3 uPo;float gRu=.34,gMe=0.;vec3 gFe=vec3(0.);
vec3 plaque(float h){float u=vOb.x+.26;gRu=.5;gMe=0.;if(u<.035||u>.485)return vec3(.012,.05,.30);float k=floor((u-.05)/.060),f=fract((u-.05)/.060);if(k==2.||k==5.)return abs(h)<.006&&abs(f-.5)<.2?vec3(.05):vec3(.72);float g=step(.42,fract(sin(dot(vec3(k,floor(f*4.),floor((h+.034)/.017)),vec3(12.99,78.2,37.7))+vV.x*.0031)*437.5));return f>.14&&f<.86&&abs(h)<.034&&g>.5?vec3(.07):vec3(.72);}
vec3 carrosse(){float s=vU.x,v=vU.y,x=abs(vOb.x),y=vOb.y,D=uK.x*.5,L=uK.y,fi=max(.0045,length(fwidth(vOb)))*.8;vec3 c=pow(vec3(floor(vV.x/65536.),mod(floor(vV.x/256.),256.),mod(vV.x,256.))/255.,vec3(2.2));gRu=.24;gMe=.22;
 if(s<-50.){float r=length(vOb.yz);gRu=.9;gMe=0.;if(v<uK.z*.69){float a=abs(fract(atan(vOb.y,vOb.z)/6.28318*5.)-.5)*r*1.26;bool ra=a<.022+.02*r||r<.05||r>uK.z*.60;gRu=ra?.38:.9;gMe=ra?.5:0.;return ra?vec3(.42,.43,.45):vec3(.012);}return vec3(.018);}
 if(s>50.)return c;
 if(v<1.5){gRu=.95;gMe=0.;return vec3(.010);}
 if(v<2.25){gRu=.8;gMe=0.;return vec3(.022);}
 float t=clamp(v-5.,0.,1.);bool cab=s<mix(uG.x-.14,uG.y-.02,t)&&s>mix(uG.z,uG.w,t);
 bool vl=v>5.10&&v<5.94&&cab&&abs(s-uPo.x)>.035,pb=v>6.12&&s<uG.x-.03&&s>uG.y+.02,lu=v>6.15&&s<uPo.z-.0-0.&&false;
 if(vl||pb||(v>6.12&&s<uK.w&&s>uK.w-.30)){gRu=.04;gMe=.72;return vec3(.085,.098,.104);}
 if(v>5.&&v<5.12&&cab){gRu=.4;return vec3(.02);}
 float j=min(abs(s-uPo.x),min(abs(s-uPo.y),abs(s-uPo.z)));if(v>2.4&&v<5.&&j<.006)return c*.12;
 if(v>4.1&&v<4.35&&(abs(s-uPo.x-.13)<.075||abs(s-uPo.z-.13)<.075)){return c*.35;}
 if(s>D-.40&&v>3.35&&v<4.75&&x>L*.55&&s<D-.03){gRu=.08;gFe=vec3(1.,.93,.80)*vV.z*3.2;float o=min(length(vec2(x-L*.72,(v-4.05)*.16)),length(vec2(x-L*.88,(v-4.10)*.16)));gMe=.6;if(o<.058)return vec3(.66,.68,.70)*(.55+.45*smoothstep(.012,.05,o));if(abs(v-3.52)<.06)return vec3(.42,.43,.45);return vec3(.045,.05,.055);}
 if(s<-D+.24&&v>3.3&&v<5.2&&x>L*.60){gRu=.12;gFe=vec3(1.,.012,.006)*(vV.z*.55+vV.w*1.2);if(v>3.86&&v<4.10){gFe*=.15;return vec3(.50,.50,.49);}float b=abs(fract(v*4.5)-.5)*2.;return mix(vec3(.085,.003,.003),vec3(.36,.012,.010),smoothstep(.12,.5,b));}
 if(s>D-.30&&abs(y-.45)<.052&&x<.26)return plaque(y-.45);if(s>D-.10){if(y<.60&&y>.30&&x<L*.62){gRu=.6;gMe=0.;return vec3(.015)*(1.+step(.5,fract(y*28.)));}}
 if(s<-D+.14&&abs(y-.62)<.052&&x<.26)return plaque(y-.62);
 // hayon, pare-chocs, capot : joints de tôle ; poussière en bas de caisse
 if(s<-D+.16&&abs(y-.62)<.075&&x<.30)return c*.22;
 float l=9.;if(s<-D+.5){l=min(l,abs(y-.49));if(y>.49&&v<6.1)l=min(l,abs(x-L*.585));}
 if(s>uG.x+.03&&v>4.6){if(s<D-.25)l=min(l,abs(x-L*.80));if(x<L*.80)l=min(l,abs(s-D+.25));}
 if(s>D-.45&&v<4.6)l=min(l,abs(y-.58)+step(x,L*.5)*9.);
 c*=1.-.80*(1.-smoothstep(fi*.5,fi*1.3,l))*clamp(.011/fi,.12,1.);
 if(s<-D+.35&&y<.36&&x<L*.8){gRu=.8;gMe=0.;return vec3(.020);}
 if(abs(s)<D-.42)c*=1.-.16*(1.-smoothstep(.0,.16,abs(v-3.45)))*step(v,3.45)+.05*(1.-smoothstep(.0,.16,abs(v-3.6)));
 float sa=(.25+.75*fract(vV.x*.00137+vV.y*.31))*smoothstep(.72,.22,y);c=mix(c,vec3(.19,.165,.13),sa*.42);gRu=mix(gRu,.75,sa*.6);gMe*=1.-sa*.7;
 return c;}`;
// ombre portée : la silhouette couchée sur le sol suivant le soleil, effacée là où la ville fait déjà de l'ombre
const uRe={value:new T.Vector2(1,1)},taille=r=>{const c=r.getRenderTarget();c?uRe.value.set(c.width,c.height):r.getDrawingBufferSize(uRe.value)};
// ombre portée à plat ; profondeur calculée sur le plan du sol, identique pour tous les membres : chaque point n'est assombri qu'une fois
function ombreSol(anim,U,uPl,uSo){const m=new T.ShadowMaterial({transparent:true,depthWrite:true,depthFunc:T.LessDepth,opacity:.62,color:0x0a0d14});m.side=T.FrontSide;m.fog=true;m.customProgramCacheKey=()=>'ombre_'+(anim===PIETON?'p':'v');
 m.onBeforeCompile=s=>{s.uniforms.uSol=U.soleil;s.uniforms.uPl=uPl;s.uniforms.uSo=uSo;s.uniforms.uRe=uRe;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec3 uSol;flat varying vec4 vPla,vPro;flat varying vec2 vPrz;\n'+anim).replace('#include <beginnormal_vertex>','vec3 aP=position,objectNormal=normal;anime(aP,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=aP;')
  .replace('#include <project_vertex>',`vec4 wO=modelMatrix*instanceMatrix*vec4(transformed,1.);{vec3 o=(modelMatrix*instanceMatrix[3]).xyz,up=normalize(mat3(modelMatrix)*instanceMatrix[1].xyz),d=normalize(vec3(uSol.x,max(uSol.y,.22),uSol.z));float h=max(dot(wO.xyz-o,up),0.);wO.xyz-=d*h/max(dot(d,up),.15);float hs=.040+fract(o.x*7.3+o.z*3.1)*.012;wO.xyz+=up*hs;vec3 nv=normalize((viewMatrix*vec4(up,0.)).xyz);vPla=vec4(nv,dot(nv,(viewMatrix*vec4(o+up*hs,1.)).xyz));vPro=vec4(projectionMatrix[0][0],projectionMatrix[1][1],projectionMatrix[2][0],projectionMatrix[2][1]);vPrz=vec2(projectionMatrix[2][2],projectionMatrix[3][2]);transformedNormal=(viewMatrix*vec4(up,0.)).xyz;}
  vec4 mvPosition=viewMatrix*wO;gl_Position=projectionMatrix*mvPosition;`).replace('#include <worldpos_vertex>','vec4 worldPosition=wO;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uSo;uniform vec2 uRe;flat varying vec4 vPla,vPro;flat varying vec2 vPrz;').replace('#include <logdepthbuf_fragment>','vec3 ray=vec3((gl_FragCoord.xy/uRe*2.-1.+vPro.zw)/vPro.xy,-1.);float tr=vPla.w/dot(vPla.xyz,ray);gl_FragDepth=clamp((vPrz.y/tr-vPrz.x)*.5+.5,0.,1.);').replace('opacity * ( 1.0 - getShadowMask() )','opacity*uSo*ombreVille()').replace('#include <tonemapping_fragment>','if(gl_FragColor.a<.012)discard;/* ombre invisible : ne laisse pas de profondeur, sinon les recoins en dessinent le contour */\n#include <tonemapping_fragment>')+'\n'};
 return m}
const ROBE=[0x7a2f3a,0x2f4a63,0xd9cdb6,0x3f5a46,0xb5624a,0x1f2430,0xc9a24a,0x8fa3b8],CHEM=[0xe9e8e4,0xa9bdd2,0x5f7f9c,0xd8cbb4,0x3a4454,0x8a9a86],MANT=[0xb08d62,0x2a2e38,0x6a6e74,0x7b3b34,0x8f8672,0x1b1c20],BLOU=[0x2b3140,0x1f2226,0x4a4e3c,0x5a3f2c,0x44525e,0x7d6a4e],DESS=[0xe9e6df,0xd8d9dc,0x8d9196,0x2a2d33,0xc9bda6],ECHA=[0x8c3b34,0xc9bda6,0x31503f,0x3b5a86,0xb98a4a,0x7d8288],PEAU=[0xf0d2bb,0xe6bf9f,0xd9a986,0xc08d68,0x9a6a48,0x6e4830],HAUT=[0x2b3140,0x1f2226,0x44525e,0x7d8288,0xe9e6df,0xc9bda6,0x8c3b34,0x31503f,0x3b5a86,0xb98a4a,0x5d3d54,0xd8d9dc,0x6b7a5a,0xa9b7c6],BAS=[0x232a3a,0x2f3d57,0x1b1c1f,0x4a4742,0x8a7d68,0x5a6472,0x3a3f36],CHEV=[0x17120f,0x2c1f17,0x4a3322,0x7a5a36,0xb39763,0x8d8b88,0x5c2f1e],SAC=[0x22252b,0x3a4b3c,0x6a3b2f,0x274063,0x8a7b63],PLUIE=[0x15181d,0x1f2b45,0x5a1f24,0x2c4a3d,0x8a8f96,0x101010];
const TOLE=[0xf2f2f0,0xe6e7e8,0x17191c,0x17191c,0x4c5157,0x6f757b,0x9ea3a7,0xc3c6c8,0x23375a,0x7a1c1d,0x2f4a63,0x5b4a3c,0xb9b3a4];
export async function vie({d,nuit,U,M,pied,cap,cam,sol,rames,sc}){
 const [j,b]=await Promise.all([fetch(d+'vie.json').then(r=>r.ok?r.json():Promise.reject(new Error('vie.json'))),fetch(d+'vie.bin').then(r=>r.arrayBuffer())]),QB=new Int16Array(b),G=new T.Group(),h=alea(41),tactile=Q.nom==='leger',choix=a=>a[Math.min(a.length-1,h()*a.length|0)];
 class Voie{constructor([o,n,...r]){const[X,Z]=typeof r.at(-1)==='number'?r.slice(-2):[0,0];this.n=n;this.p=new Float32Array(n*3);this.s=new Float32Array(n);for(let i=0;i<n;i++){const k=(o+i)*3;this.p[i*3]=QB[k]/25+X;this.p[i*3+1]=QB[k+1]/100;this.p[i*3+2]=QB[k+2]/25+Z;if(i)this.s[i]=this.s[i-1]+Math.hypot(this.p[i*3]-this.p[i*3-3],this.p[i*3+2]-this.p[i*3-1])}this.L=this.s[n-1]}
  a(s,o){let a=0,b=this.n-1;s=Math.min(this.L,Math.max(0,s));while(b-a>1){const m=a+b>>1;this.s[m]<=s?a=m:b=m}const t=(s-this.s[a])/(this.s[b]-this.s[a]||1),p=this.p,i=a*3,k=b*3;o[0]=p[i]+(p[k]-p[i])*t;o[1]=p[i+1]+(p[k+1]-p[i+1])*t;o[2]=p[i+2]+(p[k+2]-p[i+2])*t;return o}}
 const uPl={value:0},uSo={value:1},cl=(m,anim)=>{m.onBeforeCompile=s=>{s.uniforms.uPl=uPl;Object.assign(s.uniforms,m.userData.u??{});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+anim).replace('#include <beginnormal_vertex>','vec3 aP=position,objectNormal=normal;anime(aP,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=aP;'+(anim===PIETON?'vCo=habit();vOb=position;vMa=vec4(aPM.y,iCb.y,aPM.w,0.);vMaC=teinte_(iCa.w);vPat=step(.5,bit_(iA.w,16.));':''));
   s.fragmentShader=anim===PIETON?s.fragmentShader.replace('#include <common>','#include <common>\n'+PIETON_F).replace('#include <color_fragment>','diffuseColor.rgb=couleurP(vCo);').replace('#include <roughnessmap_fragment>','float roughnessFactor=gRp;'):s.fragmentShader.replace('#include <common>','#include <common>\n'+AUTO_F).replace('#include <color_fragment>','diffuseColor.rgb=carrosse();').replace('#include <roughnessmap_fragment>','float roughnessFactor=gRu;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gMe;')}};
 const mesh=(g,m,mo,N,A,gO)=>{const go=gO?new T.BufferGeometry():g;if(gO){for(const k in gO.attributes)go.setAttribute(k,gO.attributes[k]);go.setIndex(gO.index)}for(const[n,t]of A){const a=new T.InstancedBufferAttribute(new Float32Array(N*t),t);a.setUsage(T.DynamicDrawUsage);g.setAttribute(n,a);go.setAttribute(n,a)}const I=new T.InstancedMesh(g,m,N),O=new T.InstancedMesh(go,mo,N);O.instanceMatrix=I.instanceMatrix;I.instanceMatrix.setUsage(T.DynamicDrawUsage);for(const x of[I,O]){x.frustumCulled=false;x.castShadow=false;x.receiveShadow=true;x.count=0;G.add(x)}O.renderOrder=1;O.onBeforeRender=taille;return{I,O,N,A:A.map(([n,t])=>[g.attributes[n],t]),n:0,fixe:0}};
 // passants
 const mp=new T.MeshStandardMaterial({roughness:.82,envMapIntensity:.9});cl(mp,PIETON);nuit(mp,'pt');const mO=ombreSol(PIETON,U,uPl,uSo),aI=[['iA',4],['iCa',4],['iCb',4]],SI=(await silhouettes(d+'passants.bin')).map(s=>({pres:mesh(s.pres,mp,mO,tactile?2:Q.nom==='ultra'?24:12,aI,s.loin),loin:mesh(s.loin,mp,mO,tactile?40:190,aI)})),PM=SI.flatMap(s=>[s.pres,s.loin]),NP=tactile?60:420,nP=()=>PM.reduce((a,m)=>a+m.n,0);
 const habille=(assis)=>{const x=h(),mo=assis?(x<.27?0:x<.48?1:x<.66?2:3):x<.19?0:x<.36?1:x<.50?2:x<.70?3:x<.85?4:5,fe=mo>2,pe=choix(PEAU),motif=mo===2||mo===4?h()<.45:mo===1?h()<.5:mo===3?h()<.4:false,ha=mo===4?choix(ROBE):mo===1?choix(CHEM):mo===5?choix(MANT):mo===0?choix(BLOU):choix(HAUT),cu=mo===2?0x22252b:0;return{mo,a:[pe,ha,choix(BAS),mo===1&&h()<.4?0x8d8b88:choix(CHEV)],b:[mo===5?choix(ECHA):choix(DESS),Math.floor(h()*255)+256*mo,choix(mo===1||mo===5?[0x2a1c14,0x17171a,0x5a4030]:mo===4?[0x2a1c14,0x9a7a58,0x17171a]:[0x1b1b1d,0xe8e6e2,0xdedbd4,0x2a2f3a,0x7a2d2a]),0],sac:choix(SAC),plu:choix(PLUIE),f:(!assis&&mo!==4&&h()<.20?2:0)+(!assis&&h()<.62?8:0)+(motif?16:0),t:(fe?.945:1.0)*(.955+.09*h())*(assis||mo===1||mo===5?1:h()<.07?.68:1)}};
 const pieton=(q,x,y,z,a,i,w,v)=>{if(nP()>=NP)return false;const s=SI[w.mo];return(q<PRES&&pose(s.pres,x,y,z,a,i,w.t,v))||pose(s.loin,x,y,z,a,i,w.t,v)},PRES=tactile?7:Q.nom==='ultra'?144:49;let fx=0,fz=1,fc=-1;const hors=(dx,dz,q)=>q>64&&dx*fx+dz*fz<fc*Math.sqrt(q);
 const VP=j.pieds.map(p=>new Voie(p)),PA=[];VP.forEach((v,i)=>{const n=1+(h()*2.9|0);for(let k=0;k<n;k++){const vi=1.02+.5*h(),ph=h()*4e3,pa=3+h()*16,de=.30+.25*h(),r=h(),duo=h()<.34;PA.push({v,vi,ph,pa,de,r,w:habille(false),k:i});if(duo)PA.push({v,vi,ph,pa,de:de-.62,r,w:habille(false),k:i})}});
 const PL=alea(77);PA.forEach((o,i)=>{const c=PA[i-1];Object.assign(o,{ch:c&&c.v===o.v&&c.ph===o.ph?c:null,ret:0,k:1,kb:1,lb:0,lf:null,vl:0,an:null,rg:0,rb:0,tS:PL()*.15,te:PL(),ma:1,att:0,fl:0,fs:1});if(o.ch)o.ch.duo=o});
 const AS=[];for(let i=0;i<j.assis.length;i+=4)AS.push({x:j.assis[i],y:j.assis[i+1],z:j.assis[i+2],a:j.assis[i+3],r:h(),w:habille(true)});
 // voitures
 /* au-delà de PRES mètres : coque allégée */const VL=[],PRES2=(tactile?32:55)**2;const VM=TYPES.map(t=>{const m=new T.MeshStandardMaterial({roughness:.3,envMapIntensity:1.25});m.userData.u={uG:{value:new T.Vector4(t.pb[0],t.pb[1],t.cu[0],t.cu[1])},uK:{value:new T.Vector4(t.L,t.W/2,t.R,t.lu[0])},uPo:{value:new T.Vector3(...t.po)}};cl(m,AUTO_V);nuit(m,'vt','outgoingLight+=gFe;');const o=ombreSol(AUTO_V,U,uPl,uSo),k=t.n==='fourgon'?.35:1;VL.push(mesh(voiture(t,5),m,o,1700*k|0,[['iV',4]]));return mesh(voiture(t),m,o,260*k|0,[['iV',4]])});
 const type=()=>{const x=h();return x<.52?0:x<.88?1:2},PK=[];for(let i=0;i<j.parc.length;i+=5){const t=type();PK.push({x:j.parc[i],y:j.parc[i+1],z:j.parc[i+2],a:j.parc[i+3],i:j.parc[i+4],t,c:t===2&&h()<.7?0xeeeeec:choix(TOLE),r:h()})}
 const VR=j.routes.map(r=>{const v=new Voie(r);v.vi=r[2];return v}),poids=VR.map(v=>v.L*Math.min(1,(v.vi.reduce((a,b)=>a+b,0)/v.vi.length/70)**2));/* la campagne garde un trafic léger, sans vider la ville */if(j.ile){const so=(a,b)=>poids.slice(a,b).reduce((x,y)=>x+y,0),k=.17*so(0,j.ile)/Math.max(1,so(j.ile));for(let i=j.ile;i<poids.length;i++)poids[i]*=k}const tot=poids.reduce((a,b)=>a+b,0),tire=()=>{let x=h()*tot;for(let i=0;i<VR.length;i++)if((x-=poids[i])<0)return VR[i];return VR[0]};
 const VO=[];for(let i=0;i<(tactile?50:120);i++){const v=tire(),t=type();VO.push({V:v,s:h()*v.L,v:4,t,c:t===2&&h()<.6?0xeeeeec:choix(TOLE),x:0,y:0,z:0,dx:0,dz:1,ro:0,fr:0,bl:0,vu:true,at:0,a:0,i:0,r:h()})}
 // ombre de contact et faisceaux
 const tex=(w,hh,f)=>{const c=document.createElement('canvas');c.width=w;c.height=hh;const x=c.getContext('2d'),m=x.createImageData(w,hh);for(let i=0;i<w*hh;i++){const v=f((i%w+.5)/w*2-1,((i/w|0)+.5)/hh*2-1);m.data[i*4]=m.data[i*4+1]=m.data[i*4+2]=v[0];m.data[i*4+3]=v[1]}x.putImageData(m,0,0);return new T.CanvasTexture(c)},pl=()=>new T.PlaneGeometry(1,1).rotateX(-PI/2),lisse=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
 const quad=(m,N)=>{const I=new T.InstancedMesh(pl(),m,N);I.instanceMatrix.setUsage(T.DynamicDrawUsage);I.frustumCulled=false;I.count=0;I.renderOrder=2;G.add(I);return I};
 const CO=quad(new T.MeshBasicMaterial({map:tex(48,48,(x,y)=>[0,165*lisse(1,.55,Math.abs(x))*lisse(1,.72,Math.abs(y))]),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),1100);
 const fa=new T.MeshBasicMaterial({map:tex(64,128,(x,y)=>{const u=(1-y)/2,l=.30+.62*u,g=lisse(l,l*.25,Math.abs(x))*lisse(0,.10,u)*lisse(1,.25,u);return[255,255*g]}),color:0xffe2b0,transparent:true,depthWrite:false,blending:T.AdditiveBlending,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3}),FA=quad(fa,60);
 const m4=new T.Matrix4(),q4=new T.Quaternion(),eu=new T.Euler(0,0,0,'YXZ'),p3=new T.Vector3(),s3=new T.Vector3(),A=[0,0,0],B=[0,0,0],C=[0,0,0];let nco=0,nfa=0;
 const pose=(m,x,y,z,a,i,e,V)=>{if(m.n>=m.N)return false;eu.set(i,a,0);m4.compose(p3.set(x,y,z),q4.setFromEuler(eu),s3.setScalar(e));m4.toArray(m.I.instanceMatrix.array,m.n*16);V.forEach((v,k)=>m.A[k][0].array.set(v,m.n*m.A[k][1]));m.n++;return true};
 const tache=(x,y,z,a,i,w,l)=>{if(nco>=1100)return;eu.set(i,a,0);m4.compose(p3.set(x,y+.028,z),q4.setFromEuler(eu),s3.set(w,1,l));m4.toArray(CO.instanceMatrix.array,nco++*16)};
 const E={voitures:true,passants:true,densite:1,heure:17,temps:{eau:0,neige:0}},der=new T.Vector3(1e9,0,0);let nfx=0,dens=-1,maqD=null,t=0,proches=[],voisins=[];
 const sac=w=>{w.b[3]=uPl.value>.5&&(w.f&8)?w.plu:w.sac;return w.b};
 function foule(H,e){const g=H<7.5?.22:H<9.5?.22+.43*(H-7.5)/2:H<11?.65+.35*(H-9.5)/1.5:H<20?1:H<22.5?1-.5*(H-20)/2.5:.5-.3*(H-22.5)/1.5;return g*(1-.38*Math.min(1,e.eau*1.4)-.25*e.neige)}
 let lacF=9;const horsF=(dx,dz,q)=>q>100&&fc>-1.5&&dx*fx+dz*fz<Math.cos(Math.min(3.1,Math.acos(Math.max(-1,fc))+.27))*Math.sqrt(q);
 function fixes(maq){der.copy(cam.position);const R=maq?1e9:tactile?90:190,r2=R*R,c=cam.position;for(const m of[...PM,...VM,...VL])m.n=0;nco=0;
  if(E.voitures)for(const k of PK){const dx=k.x-c.x,dz=k.z-c.z,q=dx*dx+dz*dz;if(q>r2||k.r>.93||horsF(dx,dz,q))continue;pose((maq||q>PRES2?VL:VM)[k.t],k.x,k.y,k.z,k.a,-k.i,1,[[k.c,k.r*6,0,0]]);if(q<4900||maq)tache(k.x,k.y,k.z,k.a,-k.i,TYPES[k.t].W+.55,TYPES[k.t].L+.55)}
  if(E.passants&&!maq){const rp=tactile?45:75,D=dens*(H=>H<8.5?.2:H>23?.5:.72)(E.heure)*(1-.95*Math.min(1,E.temps.eau*2))*(1-.8*E.temps.neige),L=[];for(const k of AS){const dx=k.x-c.x,dz=k.z-c.z,q=dx*dx+dz*dz;if(q<rp*rp&&k.r<D&&!horsF(dx,dz,q))L.push([q,k])}L.sort((a,b)=>a[0]-b[0]);for(const[q,k]of L.slice(0,tactile?40:150))pieton(q/2.2,k.x-Math.sin(k.a)*.03,k.y,k.z-Math.cos(k.a)*.03,k.a,0,k.w,[[0,0,1,k.w.f&~11],k.w.a,(k.w.b[3]=k.w.sac,k.w.b)])}
  for(const m of[...PM,...VM,...VL])m.fixe=m.n;nfx=nco}
 // ---------- ce que voit un passant, cinq à huit fois par seconde : voitures, visiteur, autres passants. Il en tire une allure (kb), un écart (lb) et un regard (rb).
 const cale=a=>Math.atan2(Math.sin(a),Math.cos(a));
 function sentir(o,ax,az,x,y,z,ux,uz,q,vol){let k=1,lb=0,tx=null,tz=0,pr=0,danger=false;const nx=-uz,nz=ux,la=o.duo?.35:0,cur=(x-ax)*nx+(z-az)*nz,voir=(X,Z,p)=>{if(p>pr){pr=p;tx=X;tz=Z}};
  /* contourne une boîte de demi-largeur he centrée à cA de l'axe du trajet */const ecarte=(cA,he)=>{if(Math.abs(o.de-cA)>=he)return;const g=cA-he,d=cA+he;lb=(Math.abs(g-cur)<Math.abs(d-cur)?g:d)-o.de};
  if(E.voitures||E.auto?.la)for(const a of E.auto?.la?[...VO,AU]:VO){if(!a.vu)continue;const dx=a.x-x,dz=a.z-z,d2=dx*dx+dz*dz;if(d2>900||Math.abs(a.y-y)>3)continue;const W=TYPES[a.t].W/2,D=TYPES[a.t].L/2,f=-(dx*a.dx+dz*a.dz),l=-(dx*a.dz-dz*a.dx),lv=(ux*a.dz-uz*a.dx)*o.vi,va=a.v<.6&&a.ins?3.2:a.v,hw=W+.62+la;if(d2<200)danger=true;
   if(va>=.6){if(f<-D)continue;const tv=(f-D)/va,tr=(f+D)/va,de=Math.abs(l)<hw;
    if(!de&&l*lv<0&&Math.abs(lv)>.35){const t1=(Math.abs(l)-hw)/Math.abs(lv),t2=(Math.abs(l)+hw)/Math.abs(lv);if(t1<1.0&&tr>t1-.3&&tv<t2+(o.att>9?-1.2:.5+.7*o.te)){k=0;voir(a.x,a.z,3)}else if(t1<3&&tv<7)voir(a.x,a.z,1)}
    else if(de&&f>0&&tv<3.2&&k){k=1.5+.25*o.te;voir(a.x,a.z,2.5)}}
   else if(d2<90){const co=dx*ux+dz*uz,cA=(a.x-ax)*nx+(a.z-az)*nz,he=Math.abs(nx*a.dx+nz*a.dz)*D+Math.abs(nx*a.dz-nz*a.dx)*W+.42+la,hf=Math.abs(ux*a.dx+uz*a.dz)*D+Math.abs(ux*a.dz-uz*a.dx)*W+.3;if(co-hf<2.8&&co+hf>-.1&&Math.abs(o.de-cA)<he){ecarte(cA,he);if(Math.abs(lb)>4){lb=0;k=co-hf<.7?0:k}else if(co-hf<.4&&Math.abs(cur-cA)<he-.15)k=Math.min(k,.12)}if(Math.abs(l)<hw+1.2&&f>0&&f<7)voir(a.x,a.z,1.5)}}
  if(E.klax&&t-E.klax.t<1.6){const dx=E.klax.x-x,dz=E.klax.z-z,d=Math.hypot(dx,dz);if(d<18){voir(E.klax.x,E.klax.z,4);if(k>=1&&d<9)k=1.6}}
  if(!vol&&!E.auto?.bord&&Math.abs(y-pied.y)<2){const dx=pied.x-x,dz=pied.z-z,f=dx*ux+dz*uz,d=Math.hypot(dx,dz);if(d<4.2&&f>-.5){if(f>0&&f<3.4){ecarte((pied.x-ax)*nx+(pied.z-az)*nz,.95+la);if(d<1&&k>.5)k=.5}if(o.te>.3&&d<3.6)voir(pied.x,pied.z,2)}}
  if(q<1100&&!lb)for(const b of voisins){if(b[3]===o||b[3]===o.duo||!b[3])continue;const dx=b[0]-x,dz=b[2]-z,f=dx*ux+dz*uz;if(f<.05||f>2.4)continue;const c=dx*nx+dz*nz;if(Math.abs(c)>.55+la)continue;lb=(c>0?-1:1)*(.62+la-Math.abs(c));if(f<.75&&k>.6)k=.6;break}
  // une pause de temps en temps, loin des voitures : une vitrine, un téléphone
  if(o.fl>0){o.fl-=.15;if(danger||k!==1)o.fl=0;else{k=0;if(!pr){tx=x+ux*2+nx*4*o.fs;tz=z+uz*2+nz*4*o.fs;pr=.5}}}else if(!danger&&PL()<.0011){o.fl=2.5+5*PL();o.fs=PL()<.5?-1:1}
  o.att=k===0&&pr>=3?o.att+.15:0;o.kb=k;o.lb=lb;o.rb=0;if(pr){const g=cale(Math.atan2(tx-x,tz-z)-(o.an??0));o.rb=Math.abs(g)>2.5?0:T.MathUtils.clamp(g,-1.15,1.15)}}
 // distance libre devant une voiture
 function libre(o,c){let m=60;const D=TYPES[o.t].L/2,ess=(x,z,y,l,r)=>{const u=x-o.x,w=z-o.z,f=u*o.dx+w*o.dz;if(f<=0||f>45||Math.abs(y-o.y)>3)return false;if(Math.abs(u*o.dz-w*o.dx)<l&&f-D-r<m){m=f-D-r;return true}return false};
  o.dev=null;o.vis=false;for(const a of VO)if(a!==o&&a.vu){const s=a.dx*o.dx+a.dz*o.dz,l=s<-.5?1.15:1.85;if(s<-.75&&o.bl>4)continue;if(o.bl>7&&s<.7&&o.r<a.r)continue;if(ess(a.x,a.z,a.y,l,TYPES[a.t].L/2))o.dev=a}
  if(c<120){const appel=()=>{if(t-(o.po??-99)>14){o.po=t;o.fe=.6}},poli=o.te<.55&&o.bl<4,frein=o.v*o.v/5+D+1.5;for(const a of proches){if(ess(a[0],a[2],a[1],o.bl>5?.6:1.30,.9))o.dev=null;/* un conducteur sur deux laisse passer qui attend au bord */else if(poli&&a[3]?.att>.7&&(a[0]-o.x)*o.dx+(a[2]-o.z)*o.dz>frein&&ess(a[0],a[2],a[1],2.7,1.4)){o.dev=null;appel()}}
   if(!E.auto?.bord&&!E.vol){if(ess(pied.x,pied.z,pied.y,1.45,1.6)){o.dev=null;o.vis=true}else if(poli){const u=pied.x-o.x,w=pied.z-o.z,l=u*o.dz-w*o.dx;if(-Math.sign(l)*(fx*o.dz-fz*o.dx)>.62&&u*o.dx+w*o.dz>(o.v>.5?frein:0)&&ess(pied.x,pied.z,pied.y,3.0,1.8)){o.dev=null;appel()}}}}
  if(E.auto?.la&&ess(E.auto.x,E.auto.z,E.auto.y,o.bl>5?1.5:1.75,2)){o.dev=AU;o.vis=E.auto.bord}
  for(const r of rames?.R??[]){if(r.e==='pause')continue;for(const g of r.g)for(let e=0;e<9;e+=2.5)if(ess(g.position.x+Math.cos(g.rotation.y)*e,g.position.z-Math.sin(g.rotation.y)*e,g.position.y,2.7,1.6))o.dev=null}return m}
 // ---------- feux, stops et cédez-le-passage rencontrés par chaque itinéraire
 let CR=null;function regle(c){CR=c;for(const V of VR){V.ct=[];let a=1e9,b=1e9,d=-1e9,e=-1e9;for(let i=0;i<V.n;i++){a=Math.min(a,V.p[i*3]);d=Math.max(d,V.p[i*3]);b=Math.min(b,V.p[i*3+2]);e=Math.max(e,V.p[i*3+2])}
  for(const f of c.S){if(f.x<a-9||f.x>d+9||f.z<b-9||f.z>e+9)continue;let m=2,j=-1;for(let i=1;i<V.n;i++){const x=V.p[i*3]-f.x,z=V.p[i*3+2]-f.z,l=x*f.dx+z*f.dz;if(l>2||l<-2)continue;const t=x*-f.dz+z*f.dx;if(t<(f.un?-f.h:0)-1||t>f.h+1)continue;const u=V.p[i*3]-V.p[i*3-3],w=V.p[i*3+2]-V.p[i*3-1];if((u*f.dx+w*f.dz)<.75*Math.hypot(u,w))continue;if(Math.abs(l)<m){m=Math.abs(l);j=i}}if(j>0)V.ct.push({s:V.s[j]-((V.p[j*3]-f.x)*f.dx+(V.p[j*3+2]-f.z)*f.dz),f})}V.ct.sort((x,y)=>x.s-y.s)}}
 // personne n'arrive par une autre rue du carrefour
 const degage=(o,f)=>{const x=f.x+f.dx*7,z=f.z+f.dz*7;for(const a of E.auto?.la?[...VO,AU]:VO){if(a===o||!a.vu||a.v<1)continue;const u=x-a.x,w=z-a.z,d=Math.hypot(u,w);if(d<26&&Math.abs(a.dx*o.dx+a.dz*o.dz)<.8&&(d<7||(u*a.dx+w*a.dz)/d>.6))return false}return true};
 function carrefour(o,dt,l){o.att=o.v<.4&&!!o.dev?.att;const C=o.V.ct;if(!C?.length)return l;const a=o.s+TYPES[o.t].L/2;let c=null;for(const x of C)if(x.s>a-.5&&x!==o.fait){c=x;break}if(!c)return l;const d=Math.max(0,c.s-a-.4),k=c.f.k;if(d>45)return l;
  if(k===0){const e=CR.etat(c.f);if(e.c==='r'||e.c==='o'&&d>o.v*o.v/7){if(d<l){l=d-.05;o.att=o.v<.4}}return l}
  if(k===2&&d<15&&degage(o,c.f)){o.fait=c;return l}
  if(d<l)l=d-.05;if(o.v<.4&&d<1.8){o.att=true;o.ts=(o.ts??0)+dt;if(o.ts>(k===1?1.2:.2)&&degage(o,c.f)||o.ts>13){o.fait=c;o.ts=0}}return l}
 /** distance libre devant la voiture du visiteur : circulation, stationnement, passants, tramway */
 const AU={vu:true,t:0,get v(){return Math.abs(E.auto.v)},get ins(){return E.auto.ins},get att(){return E.auto.att},get y(){return E.auto.y},get x(){return E.auto.x},get z(){return E.auto.z},get dx(){return E.auto.dx},get dz(){return E.auto.dz}};
 function devant(o){let m=60;const D=TYPES[0].L/2,ess=(x,z,y,l,r)=>{const u=x-o.x,w=z-o.z,f=u*o.dx+w*o.dz;if(f<=0||f>45||Math.abs(y-o.y)>3)return;if(Math.abs(u*o.dz-w*o.dx)<l&&f-D-r<m)m=f-D-r};if(E.voitures){for(const a of VO)if(a.vu)ess(a.x,a.z,a.y,Math.abs(a.dx*o.dx+a.dz*o.dz)>.75?1.45:2.1,TYPES[a.t].L/2);for(const k of PK)if(k.r<=.93&&Math.abs(k.x-o.x)<45){const c=Math.abs(Math.sin(k.a)*o.dx+Math.cos(k.a)*o.dz);ess(k.x,k.z,k.y,c>.75?1.5:2.2,c>.75?TYPES[k.t].L/2:1)}}let q=m;for(const a of proches)ess(a[0],a[2],a[1],1.25,.5);o.gens=m<q;if(o.gens&&o.passe)m=q;for(const r of rames?.R??[]){if(r.e==='pause')continue;for(const g of r.g)for(let e=0;e<9;e+=2.5)ess(g.position.x+Math.cos(g.rotation.y)*e,g.position.z-Math.sin(g.rotation.y)*e,g.position.y,2.3,1.4)}return m}
 function roule(o,dt,vol){const V=o.V;if(!o.vu){o.at-=dt;if(o.at>0)return;V.a(2.4,A);if(VO.some(a=>a!==o&&a.vu&&Math.hypot(a.x-A[0],a.z-A[2])<11))return;o.vu=true;o.s=2.4;o.v=V.vi[0]/10*.7;o.bl=0;o.fait=null;o.ts=0;o.ac=o.pi=o.rea=0}
  // suivi du véhicule de tête : allure, distance et nervosité propres à chacun, à-coups limités
  const c=Math.hypot(o.x-cam.position.x,o.z-cam.position.z),l=libre(o,vol?1e9:c),lc=carrefour(o,dt,1e3),vm=Math.max(.5,(V.vi[Math.min(V.vi.length-1,o.s/6|0)]??40)/10*(U.meteoV??1)*(.86+.2*o.r)*(1+.04*Math.sin(t*.21+o.r*40))),am=1.1+1.1*o.te,v=o.v,vt=o.dev?Math.max(0,(o.dev.dx*o.dx+o.dev.dz*o.dz)*o.dev.v):0,suis=(s,u,s0)=>{const x=s0+Math.max(0,v*(1.5-.7*o.te)+v*(v-u)/(2*Math.sqrt(am*2)));return(x/Math.max(.15,s))**2};
  let ac=am*(1-Math.min(3,(v/vm)**4)-Math.max(suis(l,vt,1.7),lc<900?suis(lc+1,0,1):0));if(v<.05&&ac>.05){o.rea+=dt;if(o.rea<.2+1.1*(1-o.te))ac=0}else if(v>.4||ac<=0)o.rea=0;
  ac=Math.max(-7,ac);const dj=ac-o.ac;o.ac+=T.MathUtils.clamp(dj,-(ac<-3?40:7)*dt,2.6*dt);if(v<.05&&ac<=.05)o.ac=0;o.v=Math.max(0,Math.min(v+o.ac*dt,Math.sqrt(14*Math.max(0,Math.min(l-.7,lc)))));if(o.v<.03&&ac<.05)o.v=0;
  o.fr=T.MathUtils.lerp(o.fr,o.ac<-.4||o.v<.05?1:0,Math.min(1,dt*9));o.pi+=(T.MathUtils.clamp(-o.ac*.008,-.02,.035)-o.pi)*Math.min(1,dt*5);o.bl=o.att?0:o.v<.25?o.bl+dt:Math.max(0,o.bl-dt*2);o.ins=v<.6&&!o.att&&!o.dev&&o.bl>2.2;o.fe=Math.max(0,(o.fe??0)-dt);if(o.v>2)o.kl=false
  if(o.vis&&!o.kl&&o.bl>3.5+3*(1-o.te)&&c<45){o.kl=true;o.fe=.4;klaxon(c,.86+.3*o.r,.12+.3*o.te)}
  o.s+=o.v*dt;o.ro+=o.v*dt/TYPES[o.t].R;
  if(o.s>V.L-2.4||o.bl>16&&c>45){o.vu=false;o.at=1+h()*5;o.V=tire();return}
  V.a(o.s+1.25,A);V.a(o.s-1.25,B);const dx=A[0]-B[0],dz=A[2]-B[2],n=Math.hypot(dx,dz)||1;o.x=(A[0]+B[0])/2;o.y=(A[1]+B[1])/2;o.z=(A[2]+B[2])/2;o.dx=dx/n;o.dz=dz/n;o.a=Math.atan2(dx,dz);o.i=Math.atan2(A[1]-B[1],n);const e=.13*Math.sin(o.s*.045+o.r*20);o.x+=o.dz*e;o.z-=o.dx*e}
 // le visiteur contourne les carrosseries
 function boite(x,y,z,a,t){const dx=pied.x-x,dz=pied.z-z;if(dx*dx+dz*dz>16||Math.abs(pied.y-y)>1.6)return;const s=Math.sin(a),c=Math.cos(a),f=dx*s+dz*c,l=dx*c-dz*s,m=TYPES[t].W/2+cap.r,n=TYPES[t].L/2+cap.r;if(Math.abs(f)>=n||Math.abs(l)>=m)return;const e=n-Math.abs(f)<m-Math.abs(l)?[Math.sign(f||1)*(n-Math.abs(f)),0]:[0,Math.sign(l||1)*(m-Math.abs(l))];pied.x+=e[0]*s+e[1]*c;pied.z+=e[0]*c-e[1]*s}
 VO.forEach(o=>{o.te=PL();o.ac=o.pi=o.rea=o.fe=0;V0(o)});function V0(o){o.V.a(o.s+1.25,A);o.V.a(o.s-1.25,B);o.x=(A[0]+B[0])/2;o.y=(A[1]+B[1])/2;o.z=(A[2]+B[2])/2;o.dx=0;o.dz=1}
 const _f=new T.Vector3();function suit(dt,{vol,maq,film}){t+=dt;cam.getWorldDirection(_f);{const h=Math.hypot(_f.x,_f.z);fx=_f.x/(h||1);fz=_f.z/(h||1);fc=h<.5||maq?-2:Math.cos(Math.min(3.1,Math.atan(Math.tan(cam.fov*Math.PI/360)*cam.aspect)+.22))}const c=cam.position,e=E.temps,nd=foule(E.heure,e)*E.densite,pl=e.eau>.25?1:0;
  const ta=Math.atan2(fx,fz);let e_=Math.abs(ta-lacF);if(e_>Math.PI)e_=2*Math.PI-e_;if(der.distanceTo(c)>7||e_>.25||Math.abs(nd-dens)>.03||pl!==uPl.value||maq!==maqD||suit.f){dens=nd;uPl.value=pl;maqD=maq;suit.f=false;lacF=ta;fixes(maq)}
  for(const m of[...PM,...VM,...VL])m.n=m.fixe;nco=nfx;nfa=0;[proches,voisins]=[voisins,proches];proches.length=0;
  uSo.value=Math.min(1,sol.intensity/1.4)*(1-U.nuit.value);
  E.vol=vol||maq||!!film;
  if(E.passants&&!maq){const R=tactile?70:film?220:150,r2=R*R,L=[];for(const o of PA){if(o.r>dens)continue;const V=o.v,g=o.ch??o,T_=V.L/o.vi,cy=2*(T_+o.pa);let u=(t+o.ph-g.ret)%cy,re=false,ma=1;if(u<0)u+=cy;if(u>T_+o.pa){u-=T_+o.pa;re=true}if(u>T_){u=T_;ma=0}let s=u*o.vi;const ds=re?V.L-s:s;V.a(ds,A);const dx=A[0]-c.x,dz=A[2]-c.z,q=dx*dx+dz*dz;if(q>r2){o.k=o.kb=1;o.lf=o.an=null;continue}const ho=hors(dx,dz,q);if(ho&&q>2500)continue;V.a(ds+(re?-.4:.4),B);V.a(ds-(re?-.4:.4),C);let ux=B[0]-C[0],uz=B[2]-C[2];const n=Math.hypot(ux,uz)||1;ux/=n;uz/=n;
    // écart latéral dans un repère qui ne se retourne pas au demi-tour ; vitesse de pas chassé limitée
    const sg=re?-1:1,vis=sg*(o.de+(o.ch?g.lb:o.lb));if(o.lf===null){o.lf=vis;o.vl=0}const va=T.MathUtils.clamp((vis-o.lf)*2.4,-1.15,1.15);o.vl+=(va-o.vl)*Math.min(1,dt*5);o.lf+=o.vl*dt;const lat=sg*o.lf;let x=A[0]-uz*lat,z=A[2]+ux*lat;
    if(!o.ch){if(q<3600){if((o.tS-=dt)<=0){o.tS=.13+.04*o.te;sentir(o,A[0],A[2],x,A[1],z,ux,uz,q,E.vol)}}else{o.kb=1;o.lb=o.rb=0;o.att=0}o.k+=(o.kb-o.k)*Math.min(1,dt*(o.kb<o.k?6:2.6));if(o.kb===0&&o.k<.03)o.k=0;o.ret+=dt*(1-o.k)}
    if(!E.vol&&!E.auto?.bord){const px=x-pied.x,pz=z-pied.z,p=Math.hypot(px,pz);if(p<.62&&Math.abs(A[1]-pied.y)<2&&p>.01){x+=px/p*(.62-p);z+=pz/p*(.62-p)}}
    // dernier recours : jamais dans une carrosserie
    if(q<8100)for(const a of E.auto?.la?[...VO,AU]:VO){if(!a.vu)continue;const px=x-a.x,pz=z-a.z;if(px*px+pz*pz>12)continue;const l=px*a.dz-pz*a.dx,f=px*a.dx+pz*a.dz,m=TYPES[a.t].W/2+.24-Math.abs(l),h_=TYPES[a.t].L/2+.24-Math.abs(f);if(m>0&&h_>0){if(m<h_*1.6){const k=(l<0?-1:1)*m;x+=k*a.dz;z-=k*a.dx}else{const k=(f<0?-1:1)*h_;x+=k*a.dx;z+=k*a.dz}}}
    if(ho){if(q<900)proches.push([x,A[1],z,g]);continue}
    const pas=ma*o.vi*g.k,cap_=Math.atan2(ux,uz)-sg*Math.atan2(o.vl,pas+.55)*.75;if(o.an===null)o.an=cap_;o.an+=cale(cap_-o.an)*Math.min(1,dt*5);const am=ma*(g.k<.04?0:Math.min(1.2,.30+.70*g.k));o.ma+=(Math.max(am,Math.min(.45,Math.abs(o.vl)*.5))-o.ma)*Math.min(1,dt*6);const rv=ma?g.rb:0;o.rg+=(rv-o.rg)*Math.min(1,dt*(rv?5:2.5));
    o.px=x;o.py=A[1];o.pz=z;L.push([q,x,A[1],z,o.an,s/(1.40*o.w.t)*2*PI+Math.abs(o.lf)*3,o.ma,o])}
   if(1)L.sort((a,b)=>a[0]-b[0]);for(const[q,x,y,z,a,f,ma,o]of L){if(!pieton(q,x,y,z,a,0,o.w,[[f,ma,Math.abs(o.rg)>.01?o.rg-2:-2,o.w.f],o.w.a,sac(o.w)]))break;proches.push([x,y,z,o.ch??o]);if(q<2500)tache(x,y,z,a,0,.62,.62)}}
  if(E.voitures){const R=maq?1e9:film?420:tactile?160:330;for(const o of VO){roule(o,dt,vol||maq||film);if(!o.vu||o.r>.35+.65*Math.min(1,E.densite*(E.heure<7?.5:E.heure>21.5?.55:1)))continue;const q=Math.hypot(o.x-c.x,o.z-c.z);if(q>R)continue;const n=Math.max(U.nuit.value,Math.min(1,e.eau*.7+e.neige*.6));pose((maq||q*q>PRES2?VL:VM)[o.t],o.x,o.y,o.z,o.a,-o.i+o.pi,1,[[o.c,o.ro,o.fe>0?Math.max(n*.6,Math.sin(o.fe*30)>0?1.5:0):n,o.fr*.9]]);if(q<90||maq)tache(o.x,o.y,o.z,o.a,-o.i,TYPES[o.t].W+.55,TYPES[o.t].L+.55);if(U.nuit.value>.05&&nfa<60){const l=TYPES[o.t].L/2+5.6;eu.set(o.i,o.a+PI,0);m4.compose(p3.set(o.x+o.dx*l,o.y+Math.tan(o.i)*l+.05,o.z+o.dz*l),q4.setFromEuler(eu),s3.set(5.4,1,11));m4.toArray(FA.instanceMatrix.array,nfa++*16)}}
   {const o=E.auto;if(o?.la){if(!o.bord){const n=0;pose(VM[0],o.x,o.y,o.z,o.a,-o.i,1,[[o.c,o.ro,n,0]]);tache(o.x,o.y,o.z,o.a,-o.i,TYPES[0].W+.55,TYPES[0].L+.55)}else if(U.nuit.value>.05)for(const[l,w,d]of[[7,6,12],[13,10,24]]){if(nfa>=60)break;eu.set(o.i,o.a+PI,0);m4.compose(p3.set(o.x+o.dx*l,o.y+Math.tan(o.i)*l+.06,o.z+o.dz*l),q4.setFromEuler(eu),s3.set(w,1,d));m4.toArray(FA.instanceMatrix.array,nfa++*16)}}}
   if(!vol&&!maq&&!film&&!E.auto?.bord){if(E.auto?.la)boite(E.auto.x,E.auto.y,E.auto.z,E.auto.a,0);for(const o of VO)if(o.vu)boite(o.x,o.y,o.z,o.a,o.t);for(const k of PK)if(k.r<=.93)boite(k.x,k.y,k.z,k.a,k.t)}}
  for(const m of[...PM,...VM,...VL]){m.I.count=m.O.count=m.n;m.O.visible=uSo.value>.02&&!maq&&m.n>0;m.I.visible=m.n>0;const im=m.I.instanceMatrix;im.clearUpdateRanges();im.addUpdateRange(0,m.n*16);im.needsUpdate=true;for(const[a,n]of m.A){a.clearUpdateRanges();a.addUpdateRange(0,m.n*n);a.needsUpdate=true}}
  CO.count=nco;CO.instanceMatrix.clearUpdateRanges();CO.instanceMatrix.addUpdateRange(0,nco*16);CO.instanceMatrix.needsUpdate=true;FA.count=nfa;FA.visible=nfa>0;fa.opacity=.27*U.nuit.value;FA.instanceMatrix.needsUpdate=true}
 return{get t(){return t},G,E,PA,VO,PK,AS,PM,VM,devant,regle,DIM:TYPES.map(t=>[t.W,t.L]),suit,uSo,maj(){suit.f=true}}}
