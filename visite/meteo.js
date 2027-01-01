// Temps qu'il fait : sols mouillés qui reflètent la rue, pluie, neige, brume et mistral
import * as T from 'three';
import {LUMI,brancheL,horsPiece} from './lumiere.js';import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
// eau : sol mouillé, neige : couche au sol, gris : ciel couvert, dens : densité de brume, voile : brume devant le ciel, vent : feuillages
export const TEMPS={
 clair:{eau:0,neige:0,gris:0,dens:0,voile:0,vent:1,nu:1,chute:0},
 mistral:{eau:0,neige:0,gris:0,dens:-2.4e-5,voile:0,vent:3.4,nu:0,chute:0},
 brume:{eau:.15,neige:0,gris:.55,dens:3.6e-3,voile:.96,vent:.35,nu:.4,chute:0},
 pluie:{eau:1,neige:0,gris:.94,dens:6.5e-4,voile:.55,vent:1.5,nu:0,chute:1},
 neige:{eau:.12,neige:1,gris:.97,dens:1.5e-3,voile:.8,vent:.5,nu:0,chute:1}};
export const MET={u:{value:new T.Vector4()},vent:{value:1},etat:{...TEMPS.clair},but:TEMPS.clair,nom:'clair'};
// à poser juste avant le calcul de la lumière : assombrit et lisse ce qui est mouillé, blanchit ce qui regarde le ciel
export const METEO_P=`
uniform vec4 uMt;
float mH(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float mN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mH(i),mH(i+vec2(1,0)),f.x),mix(mH(i+vec2(0,1)),mH(i+vec2(1,1)),f.x),f.y);}
`;
export const meteoF=nom=>`
if(uMt.x+uMt.y>.001){mat3 mV=transpose(mat3(viewMatrix));vec3 mW=mV*(-vViewPosition)+cameraPosition,mO=normalize(mV*normal);float mC=lIrr(mW,vec3(0.,1.,0.)).x;
 float mu=uMt.x*smoothstep(.10,.45,mC)*(.30+.70*smoothstep(.0,.8,mO.y));
 diffuseColor.rgb*=mix(1.,${nom==='f'?'.80':'.56'},mu);diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*diffuseColor.rgb*1.6,mu*.25);roughnessFactor=mix(roughnessFactor,.34,mu*${nom==='f'?'.2':'.75'});
 if(uMt.y>.001){float b=mN(mW.xz*.55)*.6+mN(mW.xz*2.7+mW.y)*.3+mN(mW.xz*11.)*.1,k=${nom==='f'?'smoothstep(.62,1.06,mN(mW.xz*2.3+mW.y*1.7)*.62+mN(mW.xz*9.+mW.y*7.)*.30+mO.y*.34)*.9':'smoothstep(.50,.80,mO.y+(b-.5)*.55)'}*smoothstep(.03,.17,mC)*smoothstep(0.,.55,uMt.y*1.55-b);
  diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.835,.89)*(.93+.10*b)*(1.-.42*uNuit),k);roughnessFactor=mix(roughnessFactor,.92,k);normal=normalize(mix(normal,(viewMatrix*vec4(0.,1.,0.,0.)).xyz,k*.72));}}
#include <lights_physical_fragment>`;
// ---------- flaques et chaussée mouillée : la scène déjà rendue sert de miroir, la sonde de rue prend le relais hors champ
export class Mouille extends Pass{constructor(U,L,pas=34){super();this.enabled=false;this.needsSwap=true;this.pas=pas;
 this.u={tDiffuse:{value:null},tD:{value:null},iP:{value:new T.Matrix4()},P:{value:new T.Matrix4()},cW:{value:new T.Matrix4()},cV:{value:new T.Matrix4()},rs:{value:new T.Vector2()},uT:U.t,uMt:MET.u,uCube:L.cube,uPc:L.pc,uPr:L.pr,uG:{value:0},uPro:{value:0}};brancheL({uniforms:this.u});
 this.q=new FullScreenQuad(new T.ShaderMaterial({uniforms:this.u,depthTest:false,depthWrite:false,vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 vUv;uniform sampler2D tDiffuse,tD;uniform mat4 iP,P,cW,cV;uniform vec2 rs;uniform float uT,uPr,uG,uPro;uniform vec4 uMt;uniform samplerCube uCube;uniform vec3 uPc;${LUMI}
 float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
 vec3 vp(vec2 u){vec4 p=iP*vec4(vec3(u,textureLod(tD,u,0.).r)*2.-1.,1.);return p.xyz/p.w;}
 float lin(vec2 u){vec4 p=iP*vec4(0.,0.,textureLod(tD,u,0.).r*2.-1.,1.);return p.z/p.w;}
 // ronds dans l'eau : une goutte par case, à des instants décalés
 vec2 ronds(vec2 p,float t){vec2 g=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?3.1:4.7)+float(k)*7.3,i=floor(q),f=fract(q)-.5;float a=h(i+float(k)*3.),c=fract(t*(.9+.5*a)+a*17.);vec2 o=f-(vec2(h(i+4.),h(i+8.))-.5)*.5;float d=length(o)+1e-4,r=c*.46;g+=o/d*sin((d-r)*42.)*exp(-abs(d-r)*20.)*(1.-c)*smoothstep(.5,.38,d);}return g;}
 void main(){vec4 c=texture2D(tDiffuse,vUv);gl_FragColor=c;float d=textureLod(tD,vUv,0.).r;if(d>.99999)return;vec3 p=vp(vUv);if(-p.z>170.||-p.z<uPro)return;vec2 e=1./rs;
  vec3 r1=vp(vUv+vec2(e.x,0))-p,l1=p-vp(vUv-vec2(e.x,0)),u1=vp(vUv+vec2(0,e.y))-p,d1=p-vp(vUv-vec2(0,e.y));vec3 dx=abs(r1.z)<abs(l1.z)?r1:l1,dy=abs(u1.z)<abs(d1.z)?u1:d1;vec3 gn=normalize(cross(dx,dy)),wn=mat3(cW)*gn;if(wn.y>.9)gn=normalize(mix(gn,mat3(cV)*vec3(0.,1.,0.),smoothstep(.9,.99,wn.y)));
  float g=smoothstep(.86,.965,wn.y)*uMt.x*smoothstep(170.,70.,-p.z);if(g<.01)return;
  vec3 w=(cW*vec4(p,1.)).xyz;g*=smoothstep(.08,.19,lIrr(w,vec3(0.,1.,0.)).x)*${horsPiece('w','vec2')};if(g<.01)return; // rien n'est mouillé sous un toit
  float fl=n(w.xz*.42)*.55+n(w.xz*1.15+5.)*.3+n(w.xz*3.3)*.15,q=smoothstep(.50,.60,fl);float pr=smoothstep(17.,4.,-p.z);
  vec2 ri=ronds(w.xz,uT)*pr*uMt.x*.16,mi=(vec2(n(w.xz*19.),n(w.xz*19.+31.))-.5)*.055*smoothstep(34.,6.,-p.z)+(vec2(n(w.xz*61.),n(w.xz*61.+17.))-.5)*.05*pr;
  float ras=clamp(-dot(mat3(cW)*normalize(p),vec3(0.,1.,0.))*3.2,.04,1.);mi*=ras;vec3 N=normalize(vec3(mix(mi,vec2(0.),q*.92)+ri*mix(.35,1.,q),1.).xzy),V=normalize(p),R=reflect(V,mat3(cV)*N);vec3 Rw=mat3(cW)*R;if(Rw.y<.015){Rw.y=.015;Rw=normalize(Rw);R=mat3(cV)*Rw;}
  float co=clamp(-dot(mat3(cW)*V,N),0.,1.),F=.03+.97*pow(1.-co,4.6);F*=mix(.62,1.,q);
  // hors champ : cube de la rue, recalé sur une sphère de 14 m
  vec3 o=w-uPc;float b=dot(o,Rw),k=dot(o,o)-196.,t0=k<0.?-b+sqrt(b*b-k):14.;vec3 ref=textureLod(uCube,normalize(o+Rw*t0),mix(3.,1.2,q)).rgb*uPr;
  float j=.5+.5*fract(52.9829189*fract(dot(gl_FragCoord.xy+uG*5.588,vec2(.06711056,.00583715)))),t=.10-.006*p.z,s=.10-.004*p.z,ok=0.;vec2 hu=vec2(0.);
  for(int i=0;i<PAS;i++){vec3 x=p+gn*(.02-.0012*p.z)+R*(t+s*(j-.5));vec4 y=P*vec4(x,1.);vec2 u=y.xy/y.w*.5+.5;if(y.w<=0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.)break;float z=lin(u),D=z-x.z;
   if(D>0.&&D<max(.35,s*2.2)&&(cW*vec4(x+vec3(0.,0.,D),1.)).y>w.y+.05){float a=t-s,bb=t;for(int m=0;m<5;m++){float mm=(a+bb)*.5;vec4 yy=P*vec4(p+gn*(.02-.0012*p.z)+R*mm,1.);vec2 uu=yy.xy/yy.w*.5+.5;if(lin(uu)>(p+gn*(.02-.0012*p.z)+R*mm).z)bb=mm;else a=mm;hu=uu;}ok=1.;break;}s=s*1.19+.01;t+=s;}
  if(ok>0.){vec2 a=smoothstep(vec2(0.),vec2(.07),hu)*smoothstep(vec2(1.),vec2(.93),hu);float fo=(1.-q)*.030+.0015;vec3 m=vec3(0.);for(int m_=0;m_<7;m_++){float a_=(float(m_)-3.+(j-.75))/3.;m+=min(textureLod(tDiffuse,hu+vec2(a_*fo*.18,a_*fo),0.).rgb,vec3(6.))*(1.-.22*abs(float(m_)-3.));}m/=4.36;ref=mix(ref,m,a.x*a.y);}
  gl_FragColor.rgb=mix(c.rgb,min(ref,vec3(9.)),clamp(F*g,0.,1.));}`.replace('PAS',pas)}))}
 setSize(w,h){this.u.rs.value.set(w,h)}
 regle(cam){this.enabled=MET.u.value.x>.2;if(!this.enabled)return;const u=this.u;u.iP.value.copy(cam.projectionMatrixInverse);u.P.value.copy(cam.projectionMatrix);u.cW.value.copy(cam.matrixWorld);u.cV.value.copy(cam.matrixWorldInverse);u.uG.value=(u.uG.value+1)%8}
 render(r,W,R){this.u.tDiffuse.value=R.texture;r.setRenderTarget(this.renderToScreen?null:W);this.q.render(r)}}
// ---------- gouttes et flocons : un volume qui suit le visiteur, éclairé par les lampadaires
export class Chute{constructor(sc,U,mobile){const n=mobile?3200:9000,m=mobile?2600:8000,G=this.G=new T.Group(),uB={uT:U.t,uC:{value:new T.Vector3()},uA:{value:0},uK:{value:new T.Color()},uLam:U.lam,uLamB:U.lamB,uNuit:U.nuit,uV:MET.vent};this.uP=uB;this.uN={...uB,uA:{value:0},uPx:{value:600}};
 const LAMPE='uniform sampler2D uLam;uniform vec4 uLamB;uniform float uNuit;vec3 lampe(vec3 w){vec2 u=(w.xz-uLamB.xy)/uLamB.zw;if(uNuit<=0.||u.x<0.||u.y<0.||u.x>1.||u.y>1.)return vec3(0.);vec4 t=textureLod(uLam,u,0.);return vec3(1.,.66,.34)*t.r*5.*exp(-max(w.y-(t.g*128.-16.)-3.,0.)*.35)*uNuit;}';
 const al=a=>{for(let i=0;i<a.length;i++)a[i]=Math.random();return a},p=new Float32Array(n*6),e=new Float32Array(n*2),b=al(new Float32Array(n*3));for(let i=0;i<n;i++)for(let k=0;k<2;k++){p.set(b.subarray(i*3,i*3+3),i*6+k*3);e[i*2+k]=k}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('bout',new T.BufferAttribute(e,1));
 const mat=(u,v,f)=>new T.ShaderMaterial({uniforms:u,transparent:true,depthWrite:false,fog:false,vertexShader:v,fragmentShader:f});
 this.pl=new T.LineSegments(g,mat(this.uP,`attribute float bout;uniform float uT,uV;uniform vec3 uC,uK;varying vec4 vK;${LAMPE}
 void main(){vec3 B=vec3(26.,18.,26.),v=vec3(1.3*uV,-(8.6+2.*fract(position.x*97.)),.5*uV);vec3 q=position*B+v*uT;q=mod(q-uC,B)-B*.5+uC;q-=v*bout*.034;vec4 m=viewMatrix*vec4(q,1.);float d=length(m.xyz);vK=vec4(uK*.8+lampe(q)*.55,(1.-bout*.85)*smoothstep(13.,5.,d)*smoothstep(.5,1.6,d));gl_Position=projectionMatrix*m;}`,'uniform float uA;varying vec4 vK;void main(){gl_FragColor=vec4(vK.rgb,vK.a*uA*.26);}'));
 const g2=new T.BufferGeometry();g2.setAttribute('position',new T.BufferAttribute(al(new Float32Array(m*3)),3));
 this.ne=new T.Points(g2,mat(this.uN,`uniform float uT,uV,uPx;uniform vec3 uC,uK;varying vec4 vK;${LAMPE}
 void main(){vec3 B=vec3(30.,18.,30.),s=fract(position*vec3(71.,53.,89.));vec3 q=position*B+vec3(.7*uV,-(.9+.7*s.x),.3*uV)*uT;q.xz+=vec2(sin(uT*(.7+s.y)+s.z*40.),cos(uT*(.6+s.z)+s.x*40.))*.35;q=mod(q-uC,B)-B*.5+uC;vec4 m=viewMatrix*vec4(q,1.);float d=length(m.xyz);vK=vec4(uK*1.25+lampe(q),smoothstep(15.,8.,d)*smoothstep(.4,1.5,d));gl_PointSize=max(1.2,(.016+.022*s.y)*uPx/max(.3,-m.z));gl_Position=projectionMatrix*m;}`,'uniform float uA;varying vec4 vK;void main(){float r=length(gl_PointCoord-.5);gl_FragColor=vec4(vK.rgb,vK.a*uA*smoothstep(.5,.18,r)*.9);}'));
 for(const o of[this.pl,this.ne]){o.frustumCulled=false;o.renderOrder=5;o.visible=false;G.add(o)}sc.add(G);this.abri=0;this.a=1;this.fixe=matchMedia('(prefers-reduced-motion:reduce)').matches}
 suit(dt,t,cam,sonde,coul,haut,dehors){if(t>this.abri){this.abri=t+300;this.vise=dehors&&!sonde(cam.position)?1:0}this.a+=((this.vise??1)-this.a)*Math.min(1,dt*3);const M=MET.u.value,P=M.x*M.w*this.a,N=M.y*M.w*this.a;this.uP.uC.value.copy(cam.position);this.uP.uK.value.copy(coul);this.uP.uA.value=P;this.uN.uA.value=N;this.uN.uPx.value=haut/(2*Math.tan(cam.fov*Math.PI/360));this.pl.visible=P>.02&&MET.but.eau>.5&&!this.fixe;this.ne.visible=N>.02&&!this.fixe}}
