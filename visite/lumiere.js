// Lumière indirecte précalculée (ciel visible et rebond du soleil), reflets de rue et intérieurs derrière les vitres
import {Q} from './qualite.js';import * as T from 'three';
const gz=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()};
export const L={ciel:{value:null},a:{value:null},b:{value:null},m:{value:0},sol:{value:null},bo:{value:new T.Vector4()},di:{value:new T.Vector4()},rep:{value:new T.Vector3()},es:{value:new T.Color()},on:{value:0},cube:{value:null},pc:{value:new T.Vector3()},pr:{value:0}};
// pièces fermées où l'on entre : centre x z, axe x z, demi-longueurs (hall et grand escalier de l'université)
export const PIECES=[[913.70,162.11,.966,-.26,13.05,13.65]];
// facteur du nuanceur (GLSL et WGSL) : 0 dans une pièce, 1 dehors
export const horsPiece=(w,v2)=>PIECES.map(([x,z,a,b,l,m])=>{const f=(c,d)=>`abs(dot(${w}.xz-${v2}(${x.toFixed(2)},${z.toFixed(2)}),${v2}(${c.toFixed(3)},${d.toFixed(3)})))`;return`smoothstep(-.10,.30,max(${f(a,b)}-${l.toFixed(2)},${f(b,-a)}-${m.toFixed(2)}))`}).join('*');
export const LUMI=`
#define LUMI
uniform highp sampler3D uLC,uLA,uLB;uniform sampler2D uLZ;uniform vec4 uLbo,uLdi;uniform vec3 uLr,uLe;uniform float uLm,uLon;
vec2 lLoc(vec3 w){return vec2(w.x*uLr.x+w.z*uLr.y,w.x*uLr.y-w.z*uLr.x)/uLr.z;}
float lSol(vec3 w){return texture2D(uLZ,(lLoc(w)-uLbo.xy)*uLbo.zw).r;}
vec3 lUv(vec3 p){vec2 u=(lLoc(p)-uLbo.xy)*uLbo.zw;return vec3(u,((p.y-texture2D(uLZ,u).r-uLdi.x)/uLdi.y+.5)/uLdi.z);}
vec3 lNl(vec3 n){return vec3(n.x*uLr.x+n.z*uLr.y,n.x*uLr.y-n.z*uLr.x,n.y);}
float lSh(vec4 t,vec3 n,float k){return max(0.,(t.r+dot((t.gba*2.-1.)*3.,n)*.6667)/k);}
// x : part de ciel, y : rebond du soleil
vec2 lIrr(vec3 w,vec3 n){vec3 u=lUv(w+n*2.1),l=lNl(n);vec2 e=abs(u.xy*2.-1.);float h=1.-smoothstep(.93,.995,max(e.x,e.y));vec2 o=vec2(.5+.5*n.y,.10*(.5-.5*n.y));if(h<=0.||uLon<.5)return o;u.z=clamp(u.z,.5/uLdi.z,1.-.5/uLdi.z);
 float v=min(1.,lSh(texture(uLC,u),l,1.)),b=mix(lSh(texture(uLA,u),l,2.2),lSh(texture(uLB,u),l,2.2),uLm);return mix(o,vec2(v,b),h);}
`;
export function brancheL(s){Object.assign(s.uniforms,{uLC:L.ciel,uLA:L.a,uLB:L.b,uLZ:L.sol,uLbo:L.bo,uLdi:L.di,uLr:L.rep,uLe:L.es,uLm:L.m,uLon:L.on})}
export function chunks(CH){
 CH.lights_fragment_maps=CH.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );',`
 #ifdef LUMI
  mat3 lV=transpose(mat3(viewMatrix));vec3 lW=lV*geometryPosition+cameraPosition,lN=normalize(lV*geometryNormal);vec2 lI=lIrr(lW,lN);
  vec3 lC=getIBLIrradiance((viewMatrix*vec4(normalize(lN*.55+vec3(0.,1.,0.)),0.)).xyz);
  float lH=smoothstep(.6,.95,lN.y);/* le sol d'une rue reçoit aussi ce que renvoient les deux façades */irradiance+=lC*lI.x*(1.+.95*lH)+(uLe*lI.y*1.3*(1.+1.*lH)+lC*(.22+.42*lH)*(1.-lI.x))*vec3(.50,.44,.36)*mix(vec3(1.),vec3(1.06,1.03,1.),lH);
 #else
  irradiance += getIBLIrradiance( geometryNormal );
 #endif`).replace('radiance += iblRadiance;',`
 #ifdef LUMI
  {vec3 lR=normalize(transpose(mat3(viewMatrix))*reflect(-geometryViewDir,geometryNormal));vec2 lJ=lIrr(lW,lR);float lO=smoothstep(.08,.62,lJ.x);iblRadiance=iblRadiance*lO+irradiance*.32*(1.-lO)*vec3(.55,.48,.38);}
 #endif
 radiance += iblRadiance;`)}
export async function charge(d,R,cg,sg){
 const J=await fetch(d+'lum.json').then(r=>r.json());L.rep.value.set(cg,sg,R.k);L.bo.value.set(J.x0,J.y0,1/(J.nx*J.c),1/(J.ny*J.c));L.di.value.set(J.z0,J.cz,J.nz,0);
 const V=J.heures.map(()=>null),t3=b=>{const t=new T.Data3DTexture(new Uint8Array(b),J.nx,J.ny,J.nz);t.format=T.RGBAFormat;t.minFilter=t.magFilter=T.LinearFilter;t.unpackAlignment=1;t.needsUpdate=true;return t};
 const [c,z]=await Promise.all([gz(d+'lum_0.bin'),gz(d+'lum_sol.bin')]);L.ciel.value=t3(c);const q=new Int16Array(z),h=new Uint16Array(q.length);for(let i=0;i<q.length;i++)h[i]=T.DataUtils.toHalfFloat(q[i]/100-R.alt);
 const s=L.sol.value=new T.DataTexture(h,J.nx,J.ny,T.RedFormat,T.HalfFloatType);s.minFilter=s.magFilter=T.LinearFilter;s.unpackAlignment=1;s.needsUpdate=true;
 const C=new Uint8Array(c);let jeton=0;const vol=i=>V[i]??=gz(d+`lum_${i+1}.bin`).then(t3);
 return{async heure(h){const H=J.heures,n=++jeton;let i=0;while(i<H.length-2&&h>H[i+1])i++;const m=Math.min(1,Math.max(0,(h-H[i])/(H[i+1]-H[i])));let a,b;if(Q.nom==='leger'){const c=m<.5?i:i+1;a=b=await vol(c);V.forEach((v,j)=>{if(v&&j!==c){V[j]=null;v.then(t=>t.dispose())}})}else[a,b]=await Promise.all([vol(i),vol(i+1)]);if(n!==jeton)return;L.a.value=a;L.b.value=b;L.m.value=m;L.on.value=1},
  ouvert(p){const x=(p.x*cg+p.z*sg)/R.k,y=(p.x*sg-p.z*cg)/R.k,i=Math.floor((x-J.x0)/J.c),j=Math.floor((y-J.y0)/J.c);if(i<0||j<0||i>=J.nx||j>=J.ny)return .5;const g=q[j*J.nx+i]/100-R.alt,k=Math.min(J.nz-1,Math.max(0,Math.round((p.y-g-J.z0)/J.cz)));return C[((k*J.ny+j)*J.nx+i)*4]/255}}}
// ---------- vitres : la rue s'y reflète, la pièce se devine derrière
export const VITRE_V=['varying vec3 vWp,vTg,vNo;varying vec2 vDi;',`
#ifdef USE_INSTANCING
 {mat4 im=modelMatrix*instanceMatrix;vWp=(im*vec4(position,1.)).xyz;vTg=normalize(im[2].xyz);vNo=normalize(im[0].xyz);vDi=vec2(length(im[2].xyz),length(im[1].xyz));}
#endif`];
export const VITRE_F=`
varying vec3 vWp,vTg,vNo;varying vec2 vDi;uniform samplerCube uCube;uniform vec3 uPc;uniform float uPr;
vec3 vReflet(vec3 n,float fl){vec3 d=normalize(vWp-cameraPosition),r=reflect(d,n);vec3 p=vWp-uPc;float b=dot(p,r),c=dot(p,p)-196.;float t=c<0.?-b+sqrt(b*b-c):14.;return textureLod(uCube,normalize(p+r*t),fl).rgb;}
// pièce en boîte vue à travers la vitre : renvoie la couleur, prof = distance au fond
vec3 vPiece(float hz,float mag,out float prof){vec3 d=normalize(vWp-cameraPosition);vec3 v=vec3(dot(d,vTg),d.y,max(1e-3,-dot(d,vNo)));float W=mag>.5?max(vDi.x,2.6)*1.25:3.4,H=mag>.5?max(vDi.y,2.6):max(vDi.y+.6,2.7),D=mag>.5?3.2+hz*2.5:3.6;vec3 o=vec3(vQ.x*vDi.x,vQ.y*vDi.y+(mag>.5?.0:.55),0.);
 vec3 a=vec3(((v.x>0.?W:-W)*.5-o.x)/v.x,((v.y>0.?H:-.05)-o.y)/v.y,D/v.z);float t=max(0.,min(a.x,min(a.y,a.z)));vec3 q=o+v*t;prof=t;vec3 c;
 vec3 mur=mix(vec3(.62,.58,.52),mix(vec3(.50,.36,.25),vec3(.34,.37,.38),step(.66,fract(hz*7.))),step(.4,fract(hz*3.7)));
 if(t==a.y)c=v.y>0.?vec3(.70)+smoothstep(.16,.10,length(fract(q.xz*.8)-.5))*6.*mag:mix(vec3(.30,.21,.14),vec3(.40,.39,.37),step(.5,hz))*(.8+.3*vn(vec2(q.x*9.,q.z*1.2)));
 else{vec2 u=t==a.z?vec2(q.x,q.y):vec2(q.z,q.y);c=mur*(.92+.12*vn(u*3.));
  if(mag>.5&&u.y<2.15){vec2 e=vec2(u.x/.9,u.y/.43),i=floor(e),f=fract(e);float mt=step(.05,f.x)*step(f.x,.95);c=mix(mur*.45,mur*.30,mt);float n=5.+floor(h21(i+hz)*5.),k=floor(f.x*n),s=h21(vec2(i.x*17.+k,i.y*3.+hz*9.)),g=.42+.45*s;if(f.y<g&&f.y>.06&&s>.16&&fract(f.x*n)>.08){vec3 p=.5+.5*cos(6.283*(vec3(.02,.12,.24)+h21(vec2(i.y+hz,floor(i.x+hz*4.)))*.8+s*.22));c=mix(vec3(dot(p,vec3(.33))),p,.45)*(.45+.55*smoothstep(0.,g,f.y));}if(f.y<.06)c=vec3(.50,.42,.32);}}
 return c*(mag>.5?mix(1.,.5,t/9.)*(.55+.45*smoothstep(-.2,2.4,q.y)):exp(-q.z*.75)*.75);}
`;
// intérieurs de commerces : le type et la teinte d'accent sont codés dans la couleur de la vitre (devantures.py)
export const VITRE_B=`
vec3 vPal(float h){return pow(.5+.5*cos(6.2832*(h+vec3(0.,.33,.67))),vec3(2.4))*.8;}
vec3 vTis(float h){h=fract(h)*9.;return h<1.?vec3(.012,.013,.018):h<2.?vec3(.020,.032,.080):h<3.?vec3(.62,.58,.50):h<4.?vec3(.20,.20,.21):h<5.?vec3(.34,.20,.09):h<6.?vec3(.16,.018,.025):h<7.?vec3(.070,.13,.24):h<8.?vec3(.09,.10,.045):vec3(.52,.40,.30);}
vec3 vAcc(float a){return a<.5?vec3(.62,.58,.50):a<1.5?vec3(.62,.05,.04):a<2.5?vec3(.80,.26,.05):a<3.5?vec3(.82,.55,.08):a<4.5?vec3(.07,.34,.14):a<5.5?vec3(.05,.42,.42):a<6.5?vec3(.05,.14,.46):vec3(.62,.16,.30);}
float vRect(vec2 p,vec2 c,vec2 h){vec2 q=abs(p-c);return step(q.x,h.x)*step(q.y,h.y);}
float vEll(vec2 p,vec2 c,vec2 r){return step(length((p-c)/r),1.);}
vec3 vBoutique(int k,vec3 ac,float hz,out float prof){vec3 d=normalize(vWp-cameraPosition);vec3 v=vec3(dot(d,vTg),d.y,max(1e-3,-dot(d,vNo)));float L=vDi.x,W=max(L,2.4)*1.2,H=max(vDi.y+.15,2.5),D=2.4+hz*2.2;vec3 o=vec3(vQ.x*L,vQ.y*vDi.y,0.);
 if(k==8){prof=.05;vec2 u=vec2(vQ.x*L,vQ.y*vDi.y);vec3 c=mix(ac*.55,ac,vQ.y);float r=length(u-vec2((hz-.5)*L*.5,vDi.y*.62));c=mix(c,mix(ac,vec3(.85,.82,.76),.75),smoothstep(.62,.60,r));c=mix(c,ac*.35,smoothstep(.36,.35,length(u-vec2((hz-.5)*L*.5+.25,vDi.y*.50))));c=mix(c,vec3(.82,.80,.75),vRect(u,vec2(0.,vDi.y*.16),vec2(L*.36,.10))+vRect(u,vec2(-L*.08,vDi.y*.16-.22),vec2(L*.26,.04)));return c*.9;}
 vec3 a=vec3(((v.x>0.?W:-W)*.5-o.x)/v.x,((v.y>0.?H:-.02)-o.y)/v.y,D/v.z);float t=min(a.x,min(a.y,a.z));vec3 q=o+v*t;prof=t;vec3 c;
 vec3 mur=k==1?mix(vec3(.70,.68,.64),vec3(.42,.38,.34),step(.6,fract(hz*7.))):k==5?vec3(.56,.44,.30):k==7?mix(vec3(.44,.30,.19),vec3(.52,.47,.40),step(.5,fract(hz*7.))):k==6?vec3(.44,.43,.41):k==13?vec3(.50,.46,.40):vec3(.74,.74,.72);
 if(t==a.y){if(v.y>0.){c=vec3(k==6?.35:.66);if(k==9||k==11)c+=2.6*step(abs(fract(q.x*.7)-.5),.05);else if(k!=6&&k!=13)c+=smoothstep(.15,.09,length(fract(q.xz*.9)-.5))*5.;}else c=(k==1||k==5||k==7||k==2?vec3(.36,.25,.16)*(.8+.3*vn(vec2(q.x*9.,q.z*1.2))):vec3(.44,.43,.41)*(.9+.15*step(.5,fract(floor(q.x*2.)*.5+floor(q.z*2.)*.5))));}
 else{bool fd=t==a.z;vec2 u=fd?q.xy:q.zy;c=mur*(.94+.08*vn(u*3.));
  if(k==1){for(int j=0;j<2;j++){float y0=j==0?.95:2.02,e=u.x/.055,i=floor(e),h1=h21(vec2(i,float(j)+hz*9.)),g=h21(vec2(floor(u.x/.75),float(j)*3.+hz*5.));float b=y0-.42-.28*h21(vec2(floor(i*.25),hz));if(u.y<y0&&u.y>b&&g>.18){vec3 p=vTis(g*7.3);c=p*(.55+.45*fract(e))*(.75+.4*h1);}c=mix(c,vec3(.10),step(abs(u.y-y0-.03),.012));}}
  else if(k==2){vec2 e=vec2(u.x/.30,u.y/.36),i=floor(e),f=fract(e);float s=h21(i+hz*7.);if(f.y<.07)c=vec3(.62,.54,.42);else if(u.y<2.3&&s>.12&&f.x>.08&&f.x<.92){float hh=mix(.52,.22,smoothstep(.12,.62,f.x));if(f.y<hh)c=vTis(s*5.)*(f.y<.13?.35:1.);}}
  else if(k==3||k==11){float pas=k==3?.30:.26;vec2 e=vec2(u.x/(k==3?.085:.16),u.y/pas),i=floor(e),f=fract(e);float s=h21(i+hz*7.),bl=h21(vec2(floor(u.x/.9),i.y)+hz);c=vec3(.86,.85,.82)*(.75+.5*f.y);if(f.y<.08)c=vec3(.95);else if(u.y<2.25&&u.y>(k==11?.85:.25)&&s>.10&&f.y<.30+.45*s&&f.x>.08&&f.x<.92){c=mix(vec3(.80,.78,.74),mix(ac,vPal(bl*2.),.35),step(.42,bl)*.8+.1*s)*(.6+.5*sin(f.x*3.14));}else if(k==11&&u.y<=.85)c=vec3(.62,.62,.60)*(1.-.4*step(fract(u.y/.21),.06));}
  else if(k==4){if(fd){c=mix(c,ac*.8,vRect(u,vec2(W*.18,1.45),vec2(W*.22,.62)));c=mix(c,vec3(.85),vRect(u,vec2(W*.18,1.6),vec2(W*.13,.07)));}c=mix(c,vec3(.30,.22,.15),step(u.y,.10));}
  else if(k==5){vec2 e=vec2(u.x/.26,(u.y-1.05)/.34),i=floor(e),f=fract(e);float s=h21(i+hz*7.);if(u.y>1.95&&u.y<2.45){c=vec3(.06,.055,.05);c=mix(c,vec3(.75,.70,.60),step(.6,h21(vec2(floor(u.x/.05),floor(u.y/.07))))*step(.5,fract(u.y/.07))*step(.15,fract(u.x/.9)));}else if(u.y>1.05&&u.y<1.95){if(f.y<.08)c=vec3(.30,.20,.12);else if(s>.1&&length((f-vec2(.5,.30))/vec2(.44,.24))<1.)c=mix(vec3(.62,.36,.13),vec3(.40,.19,.06),s)*(.7+.5*f.y);else c=mur*.45;}}
  else if(k==6){c*=.75+.35*vn(u*1.7);c=mix(c,vec3(.16),fd?vRect(u,vec2(W*.24,1.02),vec2(.45,1.02))*.8:0.);}
  else if(k==7){if(fd){vec2 e=vec2(u.x/.085,(u.y-1.15)/.36),f=fract(e);float s=h21(floor(e)+hz*7.);if(u.y>1.15&&u.y<2.25){c=mur*.35;if(f.y<.07)c=vec3(.34,.22,.13);else if(f.y<.72&&s>.2&&abs(f.x-.5)<(f.y>.48?.14:.34))c=mix(vec3(.05,.16,.07),vec3(.45,.22,.06),step(.55,s))*(.6+.8*f.x);}if(u.y<1.08)c=vec3(.22,.13,.08)*(.8+.4*step(.08,fract(u.x/.6)));c=mix(c,vec3(.55,.50,.44),step(abs(u.y-1.09),.03));}else c=mix(c,mur*.5,step(u.y,1.));}
  else if(k==9){vec2 e=vec2(u.x/.11,u.y/.36),i=floor(e),f=fract(e);float s=h21(i+hz*7.),b=h21(vec2(floor(i.x/5.),i.y)+hz);if(f.y<.09)c=mix(vec3(.85),ac,.5);else if(u.y<2.1&&f.y<.55+.25*b&&f.x>.05)c=mix(vec3(.5),vPal(b*4.+s*.08),.5)*(.55+.4*f.y);else if(u.y<2.1)c=vec3(.20);}
  else if(k==10){vec2 e=vec2(u.x/.24,u.y/.20),i=floor(e),f=fract(e);c=vec3(.88,.87,.84)*(.8+.35*f.y);if(u.y>.8&&u.y<2.2){if(f.y<.07)c=vec3(.55,.50,.42);float s=h21(i+hz*7.);vec2 g=vec2(abs(f.x-.5)-.19,(f.y-.45)*.85);float r=length(g);if(s>.12&&(abs(r-.13)<.035||abs(f.x-.5)<.06&&abs(g.y)<.03))c=mix(vec3(.05),vPal(s*3.)*.5,.4);}else if(u.y<=.8)c=vec3(.42,.30,.20);}
  else if(k==13)c*=.6;
 }
 c*=mix(1.,.5,t/9.)*(.55+.45*smoothstep(-.2,2.4,q.y));
 // premier plan : étalage, mobilier, mannequins stylisés
 float z1=k==7?.95:k==4?.35:.5,s1=z1/v.z;if(s1<t&&k!=6&&k!=13&&k!=9){vec2 p=(o+v*s1).xy;float P=k==1?.92:k==7?1.35:k==4?1.45:1.;float i=floor(p.x/P+.5*step(L,1.9)),x=p.x-(i+.5-.5*step(L,1.9))*P,h=h21(vec2(i,hz*31.));vec4 m=vec4(0.);
  if(k==1){float y=p.y-.06;if(h>.14){vec3 hc=vTis(h*7.),bc=vTis(h*13.+.4)*.8;float lg=step(.5,fract(h*5.));
    float b=step(y,.95)*step(.12,y)*(lg>.5?step(abs(x),mix(.23,.13,y/.95))*step(.30,y):step(abs(x),.145)*step(.018,abs(x)));m=mix(m,vec4(bc,1.),b);
    float jb=lg*step(abs(abs(x)-.06),.03)*step(y,.31)*step(.05,y);m=mix(m,vec4(.70,.66,.60,1.),jb);
    float to=step(.88,y)*step(y,1.45)*step(abs(x),mix(.125,.19,smoothstep(.95,1.38,y)));m=mix(m,vec4(hc,1.),to);float br=step(.80,y)*step(y,1.42)*step(abs(abs(x)-.20-.05*(1.42-y)),.034);m=mix(m,vec4(hc*.85,1.),br);
    float te=max(vEll(vec2(x,y),vec2(0.,1.63),vec2(.072,.105)),step(abs(x),.032)*step(1.44,y)*step(y,1.55));m=mix(m,vec4(.72,.70,.66,1.),te);m.rgb*=1.-.45*pow(min(1.,abs(x)/.24),2.);}}
  else if(k==2){float g=floor(p.x/.42),f=fract(p.x/.42),st=.18+.20*mod(g,3.);if(p.y<st)m=vec4(vec3(.70,.67,.61)*(p.y>st-.03?1.1:.85),1.);else{float hh=mix(.17,.07,smoothstep(.2,.65,f)),s=h21(vec2(g,hz));if(f>.12&&f<.88&&p.y-st<hh)m=vec4(vTis(s*4.)*(p.y-st<.025?.4:1.),1.);}}
  else if(k==3||k==11||k==10){float g=floor(p.x/.55),hb=.45+.35*h21(vec2(g,hz*3.)),f=fract(p.x/.55);if(p.y<hb&&f>.04&&f<.96)m=vec4(mix(vec3(.72),ac,k==10?.0:.35*step(.5,h21(vec2(g,1.))))*(p.y>hb-.03?1.15:.85),1.);else{float j=floor(p.x/.09),s=h21(vec2(j,hz*5.)),fj=fract(p.x/.09);if(k!=10&&f>.1&&f<.9&&s>.35&&p.y>=hb&&p.y<hb+.08+.16*s&&abs(fj-.5)<.36)m=vec4(mix(vec3(.82,.78,.70),ac,step(.6,s))*(.65+.5*fj),1.);}}
  else if(k==4){if(h>.35&&L>1.2&&abs(x)<.33&&p.y>.85&&p.y<1.85){m=vec4(.82,.82,.80,1.);if(p.y>1.42)m.rgb=mix(ac,vec3(.75),.25);else m.rgb*=1.-.35*step(.6,fract(p.y/.075))*step(abs(x+.04),.22);}}
  else if(k==5){if(p.y<.50)m=vec4(vec3(.24,.15,.09)*(.85+.3*step(.06,fract(p.x/.35))),1.);else if(p.y<1.12){vec2 e=vec2(p.x/.17,(p.y-.50)/.31),i2=floor(e),f=fract(e);float s=h21(i2+hz*3.);m=vec4(.62,.52,.38,1.);if(f.y<.10)m.rgb=vec3(.85);else if(length((f-vec2(.5,.30))/vec2(.42,.24))<1.)m.rgb=mix(vec3(.78,.45,.15),s>.75?ac:vec3(.52,.24,.08),s)*(.75+.5*f.y);}else if(p.y<1.15)m=vec4(.80,.80,.78,1.);}
  else if(k==7){float am=vEll(p,vec2((i+.5-.5*step(L,1.9))*P,2.12),vec2(.13,.11));m=mix(m,vec4(vec3(2.3,1.6,.85),1.),am);m=mix(m,vec4(.05,.05,.05,1.),step(abs(x),.007)*step(2.22,p.y));m=mix(m,vec4(.40,.27,.16,1.),step(abs(p.y-.74),.02)*step(abs(x),.36));m=mix(m,vec4(.08,.08,.08,1.),step(p.y,.73)*step(abs(x),.025));float ch=step(abs(abs(x)-.50),.02)*step(p.y,.92)+step(abs(p.y-.46),.02)*step(abs(abs(x)-.38),.12);m=mix(m,vec4(ac*.45,1.),min(1.,ch));}
  if(m.a>.5){c=m.rgb*(.62+.38*smoothstep(0.,2.2,p.y));prof=s1;}}
 if(k==6){vec2 g=o.xy+.25*vec2(vn(o.xy*2.3+hz*9.),vn(o.yx*2.1+3.));float w=vn(vec2(g.x*5.+g.y*3.,g.y*11.-g.x*4.))*.55+vn(g*vec2(23.,9.))*.45;c=mix(c*.6,vec3(.60,.60,.58),hz>.45?.45+.5*smoothstep(.15,.7,w):.03);}
 if(k==13){float r=.75+.25*sin(vQ.x*L*38.);c=mix(c,vec3(.55,.52,.46)*r,.55*smoothstep(.16,.30,abs(vQ.x)));}
 return c;}
`;
export class Sonde{constructor(sc){this.sc=sc;this.rt=new T.WebGLCubeRenderTarget(Q.cube,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});this.vide=new T.WebGLCubeRenderTarget(4);this.cc=new T.CubeCamera(.4,2500,this.rt);this.sc.add(this.cc);this.p=new T.Vector3(1e9,0,0);L.cube.value=this.rt.texture;this.f=0}
 // la rue autour du visiteur est refilmée quand il a avancé de quelques mètres
 suit(rd,p,cache,force){if(!force&&p.distanceTo(this.p)<Q.sonde)return;this.p.copy(p);this.cc.position.copy(p).y+=1.4;this.cc.updateMatrixWorld();const v=cache.map(o=>o.visible),a=rd.shadowMap.autoUpdate,n=rd.shadowMap.needsUpdate,tm=rd.toneMapping;rd.shadowMap.autoUpdate=false;rd.shadowMap.needsUpdate=false;rd.toneMapping=T.NoToneMapping;L.cube.value=this.vide.texture;L.pr.value=0;for(const o of cache)o.visible=false;this.cc.update(rd,this.sc);cache.forEach((o,i)=>o.visible=v[i]);rd.shadowMap.autoUpdate=a;rd.shadowMap.needsUpdate=n;rd.toneMapping=tm;L.cube.value=this.rt.texture;L.pc.value.copy(this.cc.position);L.pr.value=1}}
