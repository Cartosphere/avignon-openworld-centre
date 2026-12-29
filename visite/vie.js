// Vie de rue : passants, clients de terrasse, voitures en circulation et en stationnement. Tout est modelé ici, sans marque ni personne réelle.
import * as T from 'three';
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
// ---------- le passant : 1,75 m, membres articulés dans le nuanceur. aPM = (membre, matière)
function passant(){
 const f=new Forme(),N=9,t=(S,m,c,n=N)=>f.anneaux(S,n,[m,c],[]);
 t([[.86,0,0,.150,.105],[.93,0,0,.168,.118],[1.0,0,0,.160,.112]],0,2,12);
 t([[.95,0,0,.176,.124],[1.04,0,.002,.164,.120],[1.14,0,.004,.162,.118],[1.26,0,.006,.190,.134],[1.38,0,0,.208,.126],[1.445,0,-.006,.186,.106],[1.492,0,-.010,.112,.082],[1.520,0,-.006,.064,.064]],0,1,14);
 t([[1.48,0,-.006,.056,.058],[1.57,0,.004,.051,.056]],0,0);
 f.boule(0,1.645,.012,.077,.122,.098,14,10,[0,0],[]);f.boule(0,1.632,.108,.012,.024,.017,6,4,[0,0],[]);
 f.boule(0,1.663,-.003,.085,.122,.108,16,12,[0,4],[],(y,z)=>y>1.705||z<.014&&y>1.565||z<.05&&y>1.67);
 t([[1.36,0,-.075,.075,.022],[1.45,0,-.085,.092,.036],[1.56,0,-.066,.092,.052],[1.68,0,-.036,.086,.074]],11,4);
 for(const[s,u,a,c,j]of[[1,1,3,5,7],[-1,2,4,6,8]]){
  t([[1.474,s*.150,-.006,.030,.040],[1.440,s*.182,-.005,.042,.056],[1.375,s*.203,-.004,.050,.058],[1.27,s*.215,-.004,.050,.055],[1.12,s*.224,-.006,.044,.048]],u,1);
  t([[1.14,s*.222,-.006,.040,.042],[1.02,s*.226,-.002,.036,.037],[.90,s*.228,.004,.028,.030]],a,5);t([[.905,s*.228,.004,.022,.027],[.86,s*.226,.008,.022,.038],[.80,s*.222,.014,.019,.036],[.745,s*.218,.02,.012,.022]],a,0,8);
  t([[.95,s*.082,0,.084,.102],[.84,s*.090,0,.088,.098],[.66,s*.092,.004,.075,.083],[.47,s*.092,.006,.062,.068]],c,2,10);
  t([[.50,s*.092,.004,.062,.068],[.36,s*.092,-.006,.059,.068],[.20,s*.092,-.006,.054,.060],[.055,s*.092,.0,.055,.064]],j,6,10);
  t([[0,s*.092,.045,.044,.128],[.035,s*.092,.046,.045,.130],[.065,s*.092,.030,.040,.100],[.10,s*.091,-.004,.038,.052]],j,3,10)}
 t([[.50,0,0,.225,.190],[.66,0,0,.205,.170],[.82,0,0,.186,.140],[.97,0,0,.170,.120]],9,2,14);
 t([[1.05,0,-.185,.130,.070],[1.10,0,-.195,.148,.085],[1.32,0,-.190,.145,.082],[1.42,0,-.170,.110,.058],[1.44,0,-.165,.06,.03]],10,7,12);
 for(const s of[-1,1])t([[1.12,s*.10,-.12,.016,.03],[1.25,s*.125,.118,.018,.014],[1.38,s*.12,.112,.018,.014],[1.462,s*.10,-.02,.018,.05]],10,7,6);
 t([[1.18,-.225,.33,.011,.011],[1.30,-.225,.33,.010,.010],[2.02,-.18,.16,.006,.006]],12,8,5);
 {const o=f.p.length/3,n=8;const R=[[2.10,.03],[2.075,.20],[2.0,.38],[1.90,.52]];for(const[y,r]of R)for(let k=0;k<n*2;k++){const a=k/n*PI,q=r*(k%2?.965:1),h=y-(k%2?.0:.0)+(r>.4&&k%2?.028:0);f.p.push(-.18+q*Math.sin(a),h,.15+q*Math.cos(a));f.a.push(12,9)}for(let j=0;j<3;j++)for(let k=0;k<n*2;k++){const a=o+j*n*2+k,b=o+j*n*2+(k+1)%(n*2),c=a+n*2,d=b+n*2;f.i.push(a,c,b,b,c,d)}for(let k=0;k<n*2-1;k++)f.i.push(o,o+k,o+k+1)}
 return f.geo('aPM',2)}
const PIETON=`
attribute vec2 aPM;attribute vec4 iA,iCa,iCb;uniform float uPl;varying vec3 vCo;varying vec3 vOb;
vec2 ro_(vec2 q,float a){float c=cos(a),s=sin(a);return vec2(q.x*c+q.y*s,-q.x*s+q.y*c);}
float bit_(float f,float k){return mod(floor(f/k+.01),2.);}
void tour(inout vec3 p,inout vec3 n,float y,float a){vec2 q=ro_(vec2(p.y-y,p.z),a);p.y=q.x+y;p.z=q.y;n.yz=ro_(n.yz,a);}
void anime(inout vec3 p,inout vec3 n){float m=aPM.x,f=iA.x,am=iA.y,as=iA.z,fl=iA.w,pl=bit_(fl,8.)*uPl;
 if((m>8.5&&m<9.5&&bit_(fl,1.)<.5)||(m>9.5&&m<10.5&&bit_(fl,2.)<.5)||(m>10.5&&m<11.5&&bit_(fl,4.)<.5)||(m>11.5&&pl<.5)){p=vec3(0.,1.2,0.);return;}
 if(m>.5&&m<4.5){bool dr=mod(m,2.)<.5;float h=f+(dr?0.:3.14159),a=mix(am*.40*sin(h)+.02,.62,as),e=mix(.20+.32*am,1.05,as);if(dr&&pl>.5){a=.30;e=1.88;}if(m>2.5)tour(p,n,1.13,e);tour(p,n,1.41,a);}
 else if(m>4.5&&m<8.5){float h=f+(mod(m,2.)<.5?3.14159:0.),a=mix(am*.47*sin(h)+.03,1.47,as),k=mix(-am*.95*pow(max(cos(h),0.),1.4)-.05,-1.42,as);if(m>6.5)tour(p,n,.49,k);tour(p,n,.93,a);}
 else if(m>8.5&&m<9.5){float k=clamp((.95-p.y)/.45,0.,1.);p.z+=am*k*(.07*sin(2.*f)+sign(p.z)*.07*abs(sin(f)));}
 p.y+=am*(.016*cos(2.*f)-.012)-as*.455;}
vec3 teinte_(float v){vec3 c=vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.;return pow(c,vec3(2.2));}
vec3 habit(){float c=aPM.y;return c<.5?teinte_(iCa.x):c<1.5?teinte_(iCa.y):c<2.5?teinte_(iCa.z):c<3.5?teinte_(iCb.z):c<4.5?teinte_(iCa.w):c<5.5?teinte_(iCb.x):c<6.5?teinte_(iCb.y):c<7.5?teinte_(iCb.w):c<8.5?vec3(.05):teinte_(iCb.w);}`;
// ---------- la voiture : coque lofée le long de l'axe, passages de roue découpés, vitrages et feux dessinés dans le nuanceur
const TYPES=[
 {n:'citadine',L:3.98,W:1.75,R:.305,ex:[1.24,-1.27],h:[[1.99,.60],[1.955,.70],[1.62,.86],[1.02,.985],[.36,1.405],[-.10,1.475],[-1.0,1.455],[-1.45,1.375],[-1.80,1.03],[-1.93,.86],[-1.99,.56]],b:[[1.99,.58],[1.6,.82],[1.0,.93],[0,.955],[-1.2,1.0],[-1.75,1.02],[-1.99,.55]],w:[[1.99,.50],[1.93,.66],[1.72,.80],[1.2,.865],[-1.1,.875],[-1.65,.835],[-1.90,.74],[-1.99,.60]],pb:[1.02,.36],lu:[-1.44,-1.80],cu:[-1.42,-1.18],po:[-.22,.80,-1.02]},
 {n:'familiale',L:4.42,W:1.84,R:.335,ex:[1.38,-1.32],h:[[2.21,.68],[2.17,.80],[1.78,.98],[1.12,1.10],[.42,1.52],[-.05,1.605],[-1.2,1.585],[-1.70,1.50],[-2.02,1.14],[-2.14,.95],[-2.21,.62]],b:[[2.21,.66],[1.75,.94],[1.1,1.045],[0,1.07],[-1.4,1.11],[-1.95,1.12],[-2.21,.62]],w:[[2.21,.56],[2.14,.73],[1.9,.85],[1.3,.91],[-1.3,.92],[-1.85,.88],[-2.12,.78],[-2.21,.66]],pb:[1.12,.42],lu:[-1.70,-2.02],cu:[-1.72,-1.46],po:[-.20,.92,-1.10]},
 {n:'fourgon',L:4.96,W:1.95,R:.335,ex:[1.55,-1.52],h:[[2.48,.72],[2.44,.92],[2.02,1.12],[1.62,1.22],[.94,1.80],[.55,1.93],[-2.30,1.92],[-2.44,1.84],[-2.48,1.2],[-2.48,.55]],b:[[2.48,.70],[2.0,1.06],[1.55,1.16],[0,1.18],[-2.3,1.18],[-2.48,1.1]],w:[[2.48,.62],[2.40,.80],[2.1,.92],[1.5,.965],[-2.2,.975],[-2.42,.95],[-2.48,.90]],pb:[1.62,.94],lu:[-9,-9.1],cu:[.42,.46],po:[.36,1.30,-9]}];
function voiture(t){
 const f=new Forme(),D=(P,s)=>{let k=0;while(k<P.length-2&&s<P[k+1][0])k++;const[a,b]=[P[k],P[k+1]],u=Math.min(1,Math.max(0,(s-a[0])/(b[0]-a[0])));return a[1]+(b[1]-a[1])*u},li=(P,s)=>{let r=0,q=0;for(let k=-4;k<=4;k++){const w=Math.exp(-k*k/6),x=Math.min(t.L/2,Math.max(-t.L/2,s+k*.022));r+=w*D(P,x);q+=w}return r/q};
 const S=[];for(let s=t.L/2;s>-t.L/2+.02;s-=.066)S.push(s);S.push(-t.L/2);const n=19,o=0,Ra=t.R+.058;
 const sect=s=>{const w=li(t.w,s),h=li(t.h,s),b=Math.min(li(t.b,s),h-.012),yb=.19+.13*Math.max(0,Math.abs(s)/(t.L/2)-.82)/.18,c=Math.min(1,Math.max(0,(h-b)/.40)),xg=w*.93+(w*.94-.235-w*.93)*c;let ar=0;for(const e of t.ex){const d=Math.abs(s-e);if(d<Ra)ar=Math.max(ar,t.R+Math.sqrt(Ra*Ra-d*d))}
  const m=y=>Math.max(y,ar);return[[0,yb],[w*.86,m(yb)],[w*.975,m(yb+.09)],[w,m(yb+(b-yb)*.46)],[w*.99,Math.max(b-.07,ar+.02)],[w*.945,b],[xg,Math.max(b+.004,h-.075)],[xg-.085,Math.max(b+.008,h-.018)],[xg*.5,h],[0,h+.006]]};
 for(const s of S){const q=sect(s);for(let k=0;k<n;k++){const j=k<10?k:18-k,g=k<10?1:-1;f.p.push(g*q[j][0],q[j][1],s);f.a.push(s,j);f.b.push(0,0,0)}}
 for(let j=0;j<S.length-1;j++)for(let k=0;k<n-1;k++){const a=o+j*n+k,b=a+1,c=a+n,d=b+n;f.i.push(a,c,b,b,c,d)}
 for(const[j,g]of[[0,1],[S.length-1,-1]]){const a=j*n,c=f.p.length/3;f.p.push(0,(f.p[(a)*3+1]+f.p[(a+9)*3+1])/2,S[j]);f.a.push(S[j],3);f.b.push(0,0,0);for(let k=0;k<n-1;k++)g>0?f.i.push(c,a+k,a+k+1):f.i.push(c,a+k+1,a+k)}
 const wr=li(t.w,t.pb[0]-.1);for(const g of[-1,1])f.boule(g*(wr+.075),li(t.b,t.pb[0]-.2)+.085,t.pb[0]-.20,.095,.062,.042,8,5,[99,3],[0,0,0]);
 // roues : bande de roulement, flanc, jante en retrait
 for(const e of t.ex)for(const g of[-1,1]){const w=li(t.w,e),X=[w-.215,w-.205,w-.02,w-.005,w-.02,w-.045,w-.045],Q=[t.R*.6,t.R-.004,t.R,t.R-.03,t.R*.70,t.R*.67,.0],b=f.p.length/3,m=20;X.forEach((x,j)=>{for(let k=0;k<m;k++){const a=k/m*2*PI;f.p.push(g*x,t.R+Q[j]*Math.cos(a),e+Q[j]*Math.sin(a));f.a.push(-99,Q[j]);f.b.push(t.R,e,1)}});for(let j=0;j<X.length-1;j++)for(let k=0;k<m;k++){const a=b+j*m+k,c=b+j*m+(k+1)%m,d=a+m,h=c+m;g>0?f.i.push(a,c,d,c,h,d):f.i.push(a,d,c,c,d,h)}}
 return f.geo('aU',2,'aR',3,.62)}
const AUTO_V=`
attribute vec2 aU;attribute vec3 aR;attribute vec4 iV;varying vec2 vU;varying vec3 vOb;varying vec4 vV;
void anime(inout vec3 p,inout vec3 n){vU=aU;vV=iV;vOb=p;if(aR.z>.5){vOb=vec3(p.x,p.y-aR.x,p.z-aR.y);float c=cos(iV.y),s=sin(iV.y);p.yz=vec2(vOb.y*c-vOb.z*s,vOb.y*s+vOb.z*c)+aR.xy;n.yz=vec2(n.y*c-n.z*s,n.y*s+n.z*c);}}`;
const AUTO_F=`
varying vec2 vU;varying vec3 vOb;varying vec4 vV;uniform vec4 uG,uK;uniform vec3 uPo;float gRu=.34,gMe=0.;vec3 gFe=vec3(0.);
vec3 carrosse(){float s=vU.x,v=vU.y,x=abs(vOb.x),y=vOb.y,D=uK.x*.5,L=uK.y;vec3 c=pow(vec3(floor(vV.x/65536.),mod(floor(vV.x/256.),256.),mod(vV.x,256.))/255.,vec3(2.2));gRu=.30;gMe=.15;
 if(s<-50.){float r=length(vOb.yz);gRu=.9;gMe=0.;if(v<uK.z*.69){float a=abs(fract(atan(vOb.y,vOb.z)/6.28318*5.)-.5)*r*1.26;bool ra=a<.022+.02*r||r<.05||r>uK.z*.60;gRu=ra?.38:.9;gMe=ra?.5:0.;return ra?vec3(.42,.43,.45):vec3(.012);}return vec3(.018);}
 if(s>50.)return c;
 if(v<1.5){gRu=.95;gMe=0.;return vec3(.010);}
 if(v<2.25){gRu=.8;gMe=0.;return vec3(.022);}
 float t=clamp(v-5.,0.,1.);bool cab=s<mix(uG.x-.14,uG.y-.02,t)&&s>mix(uG.z,uG.w,t);
 bool vl=v>5.10&&v<5.94&&cab&&abs(s-uPo.x)>.035,pb=v>6.12&&s<uG.x-.03&&s>uG.y+.02,lu=v>6.15&&s<uPo.z-.0-0.&&false;
 if(vl||pb||(v>6.12&&s<uK.w&&s>uK.w-.30)){gRu=.045;gMe=0.;return vec3(.012,.014,.015);}
 if(v>5.&&v<5.12&&cab){gRu=.4;return vec3(.02);}
 float j=min(abs(s-uPo.x),min(abs(s-uPo.y),abs(s-uPo.z)));if(v>2.4&&v<5.&&j<.006)return c*.12;
 if(v>4.1&&v<4.35&&(abs(s-uPo.x-.13)<.075||abs(s-uPo.z-.13)<.075)){return c*.35;}
 if(s>D-.40&&v>3.35&&v<4.75&&x>L*.55&&s<D-.03){gRu=.08;gFe=vec3(1.,.93,.80)*vV.z*3.2;float o=length(vec2((x-uK.y*.76)*1.0,(v-4.05)*.16));return o<.085?vec3(.62,.64,.66):vec3(.05,.055,.06);}
 if(s<-D+.24&&v>3.3&&v<5.2&&x>L*.60){gRu=.12;gFe=vec3(1.,.03,.015)*(vV.z*.55+vV.w*2.2);return vec3(.30,.008,.008);}
 if(s>D-.30&&abs(y-.45)<.052&&x<.26){gRu=.5;return vec3(.72);}if(s>D-.10){if(y<.60&&y>.30&&x<L*.62){gRu=.6;gMe=0.;return vec3(.015)*(1.+step(.5,fract(y*28.)));}}
 if(s<-D+.10&&abs(y-.62)<.055&&x<.26){gRu=.5;return vec3(.72);}
 return c;}`;
// ombre portée : la silhouette couchée sur le sol suivant le soleil, effacée là où la ville fait déjà de l'ombre
function ombreSol(anim,U,uPl,uSo){const m=new T.ShadowMaterial({transparent:true,depthWrite:true,depthFunc:T.LessDepth,opacity:.62,color:0x0a0d14});m.side=T.FrontSide;m.fog=true;m.customProgramCacheKey=()=>'ombre_'+(anim===PIETON?'p':'v');
 m.onBeforeCompile=s=>{s.uniforms.uSol=U.soleil;s.uniforms.uPl=uPl;s.uniforms.uSo=uSo;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nuniform vec3 uSol;\n'+anim).replace('#include <beginnormal_vertex>','vec3 aP=position,objectNormal=normal;anime(aP,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=aP;')
  .replace('#include <project_vertex>',`vec4 wO=modelMatrix*instanceMatrix*vec4(transformed,1.);{vec3 o=(modelMatrix*instanceMatrix[3]).xyz,up=normalize(mat3(modelMatrix)*instanceMatrix[1].xyz),d=normalize(vec3(uSol.x,max(uSol.y,.22),uSol.z));float h=max(dot(wO.xyz-o,up),0.);wO.xyz-=d*h/max(dot(d,up),.15);wO.xyz+=up*(.045-PART*.0016+fract(o.x*7.3+o.z*3.1)*.012);transformedNormal=(viewMatrix*vec4(up,0.)).xyz;}
  vec4 mvPosition=viewMatrix*wO;gl_Position=projectionMatrix*mvPosition;`.replace('PART',anim===PIETON?'aPM.x':'aR.z')).replace('#include <worldpos_vertex>','vec4 worldPosition=wO;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uSo;').replace('opacity * ( 1.0 - getShadowMask() )','opacity*uSo*ombreVille()')+'\n'};
 return m}
const PEAU=[0xf0d2bb,0xe6bf9f,0xd9a986,0xc08d68,0x9a6a48,0x6e4830],HAUT=[0x2b3140,0x1f2226,0x44525e,0x7d8288,0xe9e6df,0xc9bda6,0x8c3b34,0x31503f,0x3b5a86,0xb98a4a,0x5d3d54,0xd8d9dc,0x6b7a5a,0xa9b7c6],BAS=[0x232a3a,0x2f3d57,0x1b1c1f,0x4a4742,0x8a7d68,0x5a6472,0x3a3f36],CHEV=[0x17120f,0x2c1f17,0x4a3322,0x7a5a36,0xb39763,0x8d8b88,0x5c2f1e],SAC=[0x22252b,0x3a4b3c,0x6a3b2f,0x274063,0x8a7b63],PLUIE=[0x15181d,0x1f2b45,0x5a1f24,0x2c4a3d,0x8a8f96,0x101010];
const TOLE=[0xf2f2f0,0xe6e7e8,0x17191c,0x17191c,0x4c5157,0x6f757b,0x9ea3a7,0xc3c6c8,0x23375a,0x7a1c1d,0x2f4a63,0x5b4a3c,0xb9b3a4];
export async function vie({d,nuit,U,M,pied,cap,cam,sol,rames,sc}){
 const [j,b]=await Promise.all([fetch(d+'vie.json').then(r=>r.ok?r.json():Promise.reject(new Error('vie.json'))),fetch(d+'vie.bin').then(r=>r.arrayBuffer())]),Q=new Int16Array(b),G=new T.Group(),h=alea(41),tactile=matchMedia('(pointer:coarse)').matches,choix=a=>a[Math.min(a.length-1,h()*a.length|0)];
 class Voie{constructor([o,n]){this.n=n;this.p=new Float32Array(n*3);this.s=new Float32Array(n);for(let i=0;i<n;i++){const k=(o+i)*3;this.p[i*3]=Q[k]/25;this.p[i*3+1]=Q[k+1]/100;this.p[i*3+2]=Q[k+2]/25;if(i)this.s[i]=this.s[i-1]+Math.hypot(this.p[i*3]-this.p[i*3-3],this.p[i*3+2]-this.p[i*3-1])}this.L=this.s[n-1]}
  a(s,o){let a=0,b=this.n-1;s=Math.min(this.L,Math.max(0,s));while(b-a>1){const m=a+b>>1;this.s[m]<=s?a=m:b=m}const t=(s-this.s[a])/(this.s[b]-this.s[a]||1),p=this.p,i=a*3,k=b*3;o[0]=p[i]+(p[k]-p[i])*t;o[1]=p[i+1]+(p[k+1]-p[i+1])*t;o[2]=p[i+2]+(p[k+2]-p[i+2])*t;return o}}
 const uPl={value:0},uSo={value:1},cl=(m,anim)=>{m.onBeforeCompile=s=>{s.uniforms.uPl=uPl;Object.assign(s.uniforms,m.userData.u??{});s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+anim).replace('#include <beginnormal_vertex>','vec3 aP=position,objectNormal=normal;anime(aP,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=aP;'+(anim===PIETON?'vCo=habit();vOb=position;':''));
   s.fragmentShader=anim===PIETON?s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vCo,vOb;').replace('#include <color_fragment>','diffuseColor.rgb=vCo*(1.-.05*(1.-smoothstep(1.44,1.50,vOb.y))*(.5+.5*sin(vOb.y*19.+vOb.x*31.+sin(vOb.z*27.+vOb.y*7.)*1.7)));'):s.fragmentShader.replace('#include <common>','#include <common>\n'+AUTO_F).replace('#include <color_fragment>','diffuseColor.rgb=carrosse();').replace('#include <roughnessmap_fragment>','float roughnessFactor=gRu;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gMe;')}};
 const mesh=(g,m,mo,N,A)=>{for(const[n,t]of A){const a=new T.InstancedBufferAttribute(new Float32Array(N*t),t);a.setUsage(T.DynamicDrawUsage);g.setAttribute(n,a)}const I=new T.InstancedMesh(g,m,N),O=new T.InstancedMesh(g,mo,N);O.instanceMatrix=I.instanceMatrix;I.instanceMatrix.setUsage(T.DynamicDrawUsage);for(const x of[I,O]){x.frustumCulled=false;x.castShadow=false;x.receiveShadow=true;x.count=0;G.add(x)}O.renderOrder=1;return{I,O,N,A:A.map(([n,t])=>[g.attributes[n],t]),n:0,fixe:0}};
 // passants
 const mp=new T.MeshStandardMaterial({roughness:.82,envMapIntensity:.9});cl(mp,PIETON);nuit(mp,'pt');const PM=mesh(passant(),mp,ombreSol(PIETON,U,uPl,uSo),tactile?140:420,[['iA',4],['iCa',4],['iCb',4]]);
 const habille=(assis)=>{const pe=choix(PEAU),ha=choix(HAUT),ba=choix(BAS),fe=h()<.5,ju=!assis&&fe&&h()<.30,mc=h()<.34,sh=!ju&&h()<.13;return{a:[pe,ha,ju?choix(HAUT):ba,choix(CHEV)],b:[mc?pe:ha,sh||ju?pe:ba,choix([0x1b1b1d,0xe8e6e2,0x5a4030,0x2a2f3a]),0],sac:choix(SAC),plu:choix(PLUIE),f:(ju?1:0)+(!assis&&h()<.20?2:0)+(fe&&h()<.75?4:0)+(!assis&&h()<.62?8:0),t:(fe?.945:1.0)*(.955+.09*h())*(assis?1:h()<.06?.68:1)}};
 const VP=j.pieds.map(p=>new Voie(p)),PA=[];VP.forEach((v,i)=>{const n=1+(h()*2.9|0);for(let k=0;k<n;k++){const vi=1.02+.5*h(),ph=h()*4e3,pa=3+h()*16,de=.30+.25*h(),r=h(),duo=h()<.34;PA.push({v,vi,ph,pa,de,r,w:habille(false),k:i});if(duo)PA.push({v,vi,ph,pa,de:de-.62,r,w:habille(false),k:i})}});
 const AS=[];for(let i=0;i<j.assis.length;i+=4)AS.push({x:j.assis[i],y:j.assis[i+1],z:j.assis[i+2],a:j.assis[i+3],r:h(),w:habille(true)});
 // voitures
 const VM=TYPES.map(t=>{const m=new T.MeshStandardMaterial({roughness:.3,envMapIntensity:1.25});m.userData.u={uG:{value:new T.Vector4(t.pb[0],t.pb[1],t.cu[0],t.cu[1])},uK:{value:new T.Vector4(t.L,t.W/2,t.R,t.lu[0])},uPo:{value:new T.Vector3(...t.po)}};cl(m,AUTO_V);nuit(m,'vt','outgoingLight+=gFe;');return mesh(voiture(t),m,ombreSol(AUTO_V,U,uPl,uSo),t.n==='fourgon'?150:340,[['iV',4]])});
 const type=()=>{const x=h();return x<.52?0:x<.88?1:2},PK=[];for(let i=0;i<j.parc.length;i+=5){const t=type();PK.push({x:j.parc[i],y:j.parc[i+1],z:j.parc[i+2],a:j.parc[i+3],i:j.parc[i+4],t,c:t===2&&h()<.7?0xeeeeec:choix(TOLE),r:h()})}
 const VR=j.routes.map(r=>{const v=new Voie(r);v.vi=r[2];return v}),poids=VR.map(v=>v.L*Math.min(1,(v.vi.reduce((a,b)=>a+b,0)/v.vi.length/70)**2)),tot=poids.reduce((a,b)=>a+b,0),tire=()=>{let x=h()*tot;for(let i=0;i<VR.length;i++)if((x-=poids[i])<0)return VR[i];return VR[0]};
 const VO=[];for(let i=0;i<(tactile?26:54);i++){const v=tire(),t=type();VO.push({V:v,s:h()*v.L,v:4,t,c:t===2&&h()<.6?0xeeeeec:choix(TOLE),x:0,y:0,z:0,dx:0,dz:1,ro:0,fr:0,bl:0,vu:true,at:0,a:0,i:0,r:h()})}
 // ombre de contact et faisceaux
 const tex=(w,hh,f)=>{const c=document.createElement('canvas');c.width=w;c.height=hh;const x=c.getContext('2d'),m=x.createImageData(w,hh);for(let i=0;i<w*hh;i++){const v=f((i%w+.5)/w*2-1,((i/w|0)+.5)/hh*2-1);m.data[i*4]=m.data[i*4+1]=m.data[i*4+2]=v[0];m.data[i*4+3]=v[1]}x.putImageData(m,0,0);return new T.CanvasTexture(c)},pl=()=>new T.PlaneGeometry(1,1).rotateX(-PI/2),lisse=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
 const quad=(m,N)=>{const I=new T.InstancedMesh(pl(),m,N);I.instanceMatrix.setUsage(T.DynamicDrawUsage);I.frustumCulled=false;I.count=0;I.renderOrder=2;G.add(I);return I};
 const CO=quad(new T.MeshBasicMaterial({map:tex(48,48,(x,y)=>[0,165*lisse(1,.55,Math.abs(x))*lisse(1,.72,Math.abs(y))]),transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),1100);
 const fa=new T.MeshBasicMaterial({map:tex(64,128,(x,y)=>{const u=(1-y)/2,l=.30+.62*u,g=lisse(l,l*.25,Math.abs(x))*lisse(0,.10,u)*lisse(1,.25,u);return[255,255*g]}),color:0xffe2b0,transparent:true,depthWrite:false,blending:T.AdditiveBlending,polygonOffset:true,polygonOffsetFactor:-3,polygonOffsetUnits:-3}),FA=quad(fa,60);
 const m4=new T.Matrix4(),q4=new T.Quaternion(),eu=new T.Euler(0,0,0,'YXZ'),p3=new T.Vector3(),s3=new T.Vector3(),A=[0,0,0],B=[0,0,0],C=[0,0,0];let nco=0,nfa=0;
 const pose=(m,x,y,z,a,i,e,V)=>{if(m.n>=m.N)return false;eu.set(i,a,0);m4.compose(p3.set(x,y,z),q4.setFromEuler(eu),s3.setScalar(e));m4.toArray(m.I.instanceMatrix.array,m.n*16);V.forEach((v,k)=>m.A[k][0].array.set(v,m.n*m.A[k][1]));m.n++;return true};
 const tache=(x,y,z,a,i,w,l)=>{if(nco>=1100)return;eu.set(i,a,0);m4.compose(p3.set(x,y+.028,z),q4.setFromEuler(eu),s3.set(w,1,l));m4.toArray(CO.instanceMatrix.array,nco++*16)};
 const E={voitures:true,passants:true,densite:1,heure:17,temps:{eau:0,neige:0}},der=new T.Vector3(1e9,0,0);let nfx=0,dens=-1,maqD=null,t=0,proches=[];
 const sac=w=>{w.b[3]=uPl.value>.5&&(w.f&8)?w.plu:w.sac;return w.b};
 function foule(H,e){const g=H<7.5?.22:H<9.5?.22+.43*(H-7.5)/2:H<11?.65+.35*(H-9.5)/1.5:H<20?1:H<22.5?1-.5*(H-20)/2.5:.5-.3*(H-22.5)/1.5;return g*(1-.38*Math.min(1,e.eau*1.4)-.25*e.neige)}
 function fixes(maq){der.copy(cam.position);const R=maq?1e9:tactile?90:190,r2=R*R,c=cam.position;for(const m of[PM,...VM])m.n=0;nco=0;
  if(E.voitures)for(const k of PK){const dx=k.x-c.x,dz=k.z-c.z,q=dx*dx+dz*dz;if(q>r2||k.r>.93)continue;pose(VM[k.t],k.x,k.y,k.z,k.a,-k.i,1,[[k.c,k.r*6,0,0]]);if(q<4900||maq)tache(k.x,k.y,k.z,k.a,-k.i,TYPES[k.t].W+.55,TYPES[k.t].L+.55)}
  if(E.passants&&!maq){const rp=tactile?45:75,D=dens*(H=>H<8.5?.2:H>23?.5:.72)(E.heure)*(1-.95*Math.min(1,E.temps.eau*2))*(1-.8*E.temps.neige),L=[];for(const k of AS){const dx=k.x-c.x,dz=k.z-c.z,q=dx*dx+dz*dz;if(q<rp*rp&&k.r<D)L.push([q,k])}L.sort((a,b)=>a[0]-b[0]);for(const[,k]of L.slice(0,tactile?40:150))pose(PM,k.x-Math.sin(k.a)*.03,k.y,k.z-Math.cos(k.a)*.03,k.a,0,k.w.t,[[0,0,1,k.w.f&~11],k.w.a,(k.w.b[3]=k.w.sac,k.w.b)])}
  for(const m of[PM,...VM])m.fixe=m.n;nfx=nco}
 // distance libre devant une voiture
 function libre(o,c){let m=60;const D=TYPES[o.t].L/2,ess=(x,z,y,l,r)=>{const u=x-o.x,w=z-o.z,f=u*o.dx+w*o.dz;if(f<=0||f>45||Math.abs(y-o.y)>3)return;if(Math.abs(u*o.dz-w*o.dx)<l&&f-D-r<m)m=f-D-r};
  for(const a of VO)if(a!==o&&a.vu){const s=a.dx*o.dx+a.dz*o.dz,l=s<-.5?1.15:1.85;if(s<-.75&&o.bl>4)continue;if(o.bl>7&&s<.7&&o.r<a.r)continue;ess(a.x,a.z,a.y,l,TYPES[a.t].L/2)}
  if(c<120){for(const a of proches)ess(a[0],a[2],a[1],o.bl>5?.55:1.30,.9);ess(pied.x,pied.z,pied.y,1.45,1.6)}
  for(const r of rames?.R??[]){if(r.e==='pause')continue;for(const g of r.g)for(let e=0;e<9;e+=2.5)ess(g.position.x+Math.cos(g.rotation.y)*e,g.position.z-Math.sin(g.rotation.y)*e,g.position.y,2.7,1.6)}return m}
 function roule(o,dt,vol){const V=o.V;if(!o.vu){o.at-=dt;if(o.at>0)return;V.a(2.4,A);if(VO.some(a=>a!==o&&a.vu&&Math.hypot(a.x-A[0],a.z-A[2])<11))return;o.vu=true;o.s=2.4;o.v=V.vi[0]/10*.7;o.bl=0}
  const c=Math.hypot(o.x-cam.position.x,o.z-cam.position.z),l=libre(o,vol?1e9:c)-1.6,vm=(V.vi[Math.min(V.vi.length-1,o.s/6|0)]??40)/10*(U.meteoV??1)*(.86+.2*o.r),but=Math.min(vm,Math.sqrt(2*2.3*Math.max(0,l))),av=o.v;o.v+=T.MathUtils.clamp(but-o.v,-6.5*dt,1.5*dt);if(o.v<.03)o.v=0;o.fr=T.MathUtils.lerp(o.fr,o.v<av-.012||o.v<.05?1:0,Math.min(1,dt*9));o.bl=o.v<.25?o.bl+dt:Math.max(0,o.bl-dt*2);o.s+=o.v*dt;o.ro+=o.v*dt/TYPES[o.t].R;
  if(o.s>V.L-2.4||o.bl>16&&c>45){o.vu=false;o.at=1+h()*5;o.V=tire();return}
  V.a(o.s+1.25,A);V.a(o.s-1.25,B);const dx=A[0]-B[0],dz=A[2]-B[2],n=Math.hypot(dx,dz)||1;o.x=(A[0]+B[0])/2;o.y=(A[1]+B[1])/2;o.z=(A[2]+B[2])/2;o.dx=dx/n;o.dz=dz/n;o.a=Math.atan2(dx,dz);o.i=Math.atan2(A[1]-B[1],n)}
 // le visiteur contourne les carrosseries
 function boite(x,y,z,a,t){const dx=pied.x-x,dz=pied.z-z;if(dx*dx+dz*dz>16||Math.abs(pied.y-y)>1.6)return;const s=Math.sin(a),c=Math.cos(a),f=dx*s+dz*c,l=dx*c-dz*s,m=TYPES[t].W/2+cap.r,n=TYPES[t].L/2+cap.r;if(Math.abs(f)>=n||Math.abs(l)>=m)return;const e=n-Math.abs(f)<m-Math.abs(l)?[Math.sign(f||1)*(n-Math.abs(f)),0]:[0,Math.sign(l||1)*(m-Math.abs(l))];pied.x+=e[0]*s+e[1]*c;pied.z+=e[0]*c-e[1]*s}
 VO.forEach(o=>{V0(o)});function V0(o){o.V.a(o.s+1.25,A);o.V.a(o.s-1.25,B);o.x=(A[0]+B[0])/2;o.y=(A[1]+B[1])/2;o.z=(A[2]+B[2])/2;o.dx=0;o.dz=1}
 function suit(dt,{vol,maq,film}){t+=dt;const c=cam.position,e=E.temps,nd=foule(E.heure,e)*E.densite,pl=e.eau>.25?1:0;
  if(der.distanceTo(c)>7||Math.abs(nd-dens)>.03||pl!==uPl.value||maq!==maqD||suit.f){dens=nd;uPl.value=pl;maqD=maq;suit.f=false;fixes(maq)}
  for(const m of[PM,...VM])m.n=m.fixe;nco=nfx;nfa=0;proches.length=0;
  uSo.value=Math.min(1,sol.intensity/1.4)*(1-U.nuit.value);
  if(E.passants&&!maq){const R=tactile?70:film?220:150,r2=R*R,L=[];for(const o of PA){if(o.r>dens)continue;const V=o.v,T_=V.L/o.vi,cy=2*(T_+o.pa);let u=(t+o.ph)%cy,re=false,ma=1;if(u>T_+o.pa){u-=T_+o.pa;re=true}if(u>T_){u=T_;ma=0}let s=u*o.vi;const ds=re?V.L-s:s;V.a(ds,A);const dx=A[0]-c.x,dz=A[2]-c.z,q=dx*dx+dz*dz;if(q>r2)continue;V.a(ds+(re?-.4:.4),B);V.a(ds-(re?-.4:.4),C);let ux=B[0]-C[0],uz=B[2]-C[2];const n=Math.hypot(ux,uz)||1;ux/=n;uz/=n;let x=A[0]-uz*o.de,z=A[2]+ux*o.de;
    if(!vol){const px=x-pied.x,pz=z-pied.z,p=Math.hypot(px,pz);if(p<1.7&&Math.abs(A[1]-pied.y)<2&&p>.01){x+=px/p*(1.7-p);z+=pz/p*(1.7-p)}}
    if(q<8100)for(const a of VO){if(!a.vu)continue;const px=x-a.x,pz=z-a.z;if(px*px+pz*pz>12)continue;const l=px*a.dz-pz*a.dx,f=px*a.dx+pz*a.dz,m=TYPES[a.t].W/2+.42;if(Math.abs(l)<m&&Math.abs(f)<TYPES[a.t].L/2+1.3){const k=(l<0?-1:1)*(m-Math.abs(l));x+=k*a.dz;z-=k*a.dx}}
    L.push([q,x,A[1],z,Math.atan2(ux,uz),s/(1.40*o.w.t)*2*PI,ma,o])}
   if(L.length>PM.N-PM.n)L.sort((a,b)=>a[0]-b[0]);for(const[q,x,y,z,a,f,ma,o]of L){if(!pose(PM,x,y,z,a,0,o.w.t,[[f,ma,0,o.w.f],o.w.a,sac(o.w)]))break;proches.push([x,y,z]);if(q<2500)tache(x,y,z,a,0,.62,.62)}}
  if(E.voitures){const R=maq?1e9:film?420:tactile?160:330;for(const o of VO){roule(o,dt,vol||maq||film);if(!o.vu||o.r>.35+.65*Math.min(1,E.densite*(E.heure<7?.5:E.heure>21.5?.55:1)))continue;const q=Math.hypot(o.x-c.x,o.z-c.z);if(q>R)continue;const n=Math.max(U.nuit.value,Math.min(1,e.eau*.7+e.neige*.6));pose(VM[o.t],o.x,o.y,o.z,o.a,-o.i,1,[[o.c,o.ro,n,o.fr*.9]]);if(q<90||maq)tache(o.x,o.y,o.z,o.a,-o.i,TYPES[o.t].W+.55,TYPES[o.t].L+.55);if(U.nuit.value>.05&&nfa<60){const l=TYPES[o.t].L/2+5.6;eu.set(o.i,o.a+PI,0);m4.compose(p3.set(o.x+o.dx*l,o.y+Math.tan(o.i)*l+.05,o.z+o.dz*l),q4.setFromEuler(eu),s3.set(5.4,1,11));m4.toArray(FA.instanceMatrix.array,nfa++*16)}}
   if(!vol&&!maq&&!film){for(const o of VO)if(o.vu)boite(o.x,o.y,o.z,o.a,o.t);for(const k of PK)if(k.r<=.93)boite(k.x,k.y,k.z,k.a,k.t)}}
  for(const m of[PM,...VM]){m.I.count=m.O.count=m.n;m.O.visible=uSo.value>.02&&!maq&&m.n>0;m.I.visible=m.n>0;const im=m.I.instanceMatrix;im.clearUpdateRanges();im.addUpdateRange(0,m.n*16);im.needsUpdate=true;for(const[a,n]of m.A){a.clearUpdateRanges();a.addUpdateRange(0,m.n*n);a.needsUpdate=true}}
  CO.count=nco;CO.instanceMatrix.clearUpdateRanges();CO.instanceMatrix.addUpdateRange(0,nco*16);CO.instanceMatrix.needsUpdate=true;FA.count=nfa;FA.visible=nfa>0;fa.opacity=.27*U.nuit.value;FA.instanceMatrix.needsUpdate=true}
 return{G,E,PA,VO,PK,AS,PM,VM,suit,uSo,maj(){suit.f=true}}}
