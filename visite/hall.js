// Hall de l'université : matières et lumière propres à l'intérieur.
// La lumière est calculée dans le nuanceur : ciel vu par les fenêtres et la porte, taches de soleil à travers les croisées, rebonds, appliques.
import * as T from 'three';
const COTES={o:[920.5324,-154.3425],u:[.959765,.280805],z:-.44};
export const HALL=c=>`
const vec2 hO=vec2(${c.o}),hU=vec2(${c.u}),hV=vec2(-${c.u[1]},${c.u[0]});const float hZ=${c.z.toFixed(4)},hX=8.5,hY=11.7,hH=6.9,hC=12.9;
vec3 hP(vec3 w){vec2 l=lLoc(w)-hO;return vec3(dot(l,hU),dot(l,hV),w.y/uLr.z-hZ);}
vec3 hD(vec3 n){vec3 l=lNl(n);return vec3(dot(l.xy,hU),dot(l.xy,hV),l.z);}
float hArc(vec2 q,float r,float z,float k,float w){float d=q.y<z?abs(q.x)-r:(length(vec2(q.x,(q.y-z)/k))-r)*min(1.,k*1.3);return smoothstep(w,-w,d)*smoothstep(-w,w,q.y);}
float hFx(int i){return i==0?-6.85:6.71;}
float hBat(float x,float w,float s){return smoothstep(w+s,max(w-s,0.),abs(x));}
float hArq(vec2 q,float w){float a=abs(abs(q.x)-6.4);return max(hArc(q,1.5,3.65,1.,w),hArc(vec2(a,q.y),1.1,4.,1.,w));}
// croisée : part de lumière qui passe au plan du vitrage
float hCroisee(vec2 q,float w){float a=hArc(q-vec2(0.,1.29),.68,3.10,.35,w)*step(1.29,q.y);if(a<=0.)return 0.;float b=max(hBat(q.x,.05,w),max(hBat(abs(q.x)-.34,.014,w),hBat(abs(q.x)-.67,.05,w)));b=max(b,max(hBat(q.y-3.26,.055,w),q.y<3.26?hBat(abs(fract((q.y-1.29)/.328+.5)-.5)*.328,.014,w):hBat(q.y-3.82,.014,w)));return a*(1.-b);}
float hSoleil(vec3 p,vec3 l){if(l.y>-.02||l.z<.02||abs(p.x)>hX+.35)return 0.;float o=1.;if(p.y>hY+.1){float t=(hY+.2-p.y)/l.y;vec3 h=p+l*t;float x=h.x;o=hArq(h.xz,.02);if(p.y>14.95){h=p+l*((14.65-p.y)/l.y);o*=max(hArc(h.xz,1.4,3.6,1.,.02),step(4.75,h.x)*step(h.z,6.));}if(o<=0.)return 0.;}
 float t0=-p.y/l.y,t1=(-.62-p.y)/l.y,t2=(-1.-p.y)/l.y;if(t1<0.)return 0.;vec3 a=p+l*max(t0,0.),b=p+l*t1,c=p+l*max(t2,0.);float w=.004+.0052*t1,s=0.;
 for(int i=0;i<2;i++){float x=hFx(i);if(abs(b.x-x)<.8)s=(p.y<0.?1.:hArc(vec2(a.x-x,a.z),.80,4.4,.35,w))*hCroisee(vec2(b.x-x,b.z),w)*hArc(vec2(c.x-x,c.z-1.29),.68,3.10,.35,w);}
 float d=hArc(a.xz,1.78,4.46,1.,w)*hArc(c.xz,1.78,4.46,1.,w)*smoothstep(w,-w,b.z-4.2);if(d>0.&&p.y>3.3){vec3 e=p+l*((3.35-p.y)/l.y);d*=1.-max(hBat(e.z-2.36,.06,w),step(e.z,2.95)*max(hBat(abs(e.x)-1.69,.03,w),hBat(abs(e.x)-.97,.03,w)));}
 return max(s,d)*o;}
float hF(vec3 p,vec3 n,vec3 c,float A,float s){vec3 d=c-p;float r=dot(d,d);d*=inversesqrt(r);return max(dot(n,d),0.)*max(d.y*s,0.)*A/(3.1416*r+A);}
// part de ciel reçue par les ouvertures : hall, passage sous la galerie, cage d'escalier, accueil
float hJour(vec3 p,vec3 n){float s=0.;
 if(p.y<hY+.05&&abs(p.x)<hX+.05){for(int i=0;i<2;i++){float x=hFx(i);s+=hF(p,n,vec3(x,-.64,2.1),2.4,-1.)+hF(p,n,vec3(x,-.64,3.7),2.4,-1.);}
  s+=(hF(p,n,vec3(0.,-1.15,.9),5.,-1.)+hF(p,n,vec3(0.,-1.15,2.9),6.,-1.))*.9;s+=hF(p,n,vec3(0.,hY,2.4),9.,1.)*.40+(hF(p,n,vec3(6.4,hY,3.),5.,1.)+hF(p,n,vec3(-6.4,hY,3.),5.,1.))*.25;}
 else if(p.y>hY){bool bas=p.z<6.05&&p.y<14.9,fond=p.z<4.6&&p.y>24.6;
  if(bas)s+=hF(p,n,vec3(0.,hY,2.3),8.,-1.)*.2+(hF(p,n,vec3(6.4,hY,3.),5.,-1.)+hF(p,n,vec3(-6.4,hY,3.),5.,-1.))*.17+hF(p,n,vec3(0.,14.9,2.4),7.,1.)*.24+hF(p,n,vec3(6.15,14.9,3.6),13.,1.)*.3;
  else if(!fond){s+=(hF(p,n,vec3(-5.7,26.9,10.6),4.9,1.)+hF(p,n,vec3(6.35,26.9,10.6),4.9,1.)+hF(p,n,vec3(.3,26.9,11.4),2.2,1.))*2.5;s+=hF(vec3(p.y,p.x,p.z),vec3(n.y,n.x,n.z),vec3(25.75,7.9,5.9),3.2,1.);if(p.z<6.)s+=hF(p,n,vec3(0.,14.6,2.4),7.,-1.)*.2;}
  if(p.z<6.)s+=hF(p,n,vec3(.3,27.1,1.7),9.,1.)*(bas?.5:1.)*(abs(p.x-.3)<1.4||!fond?1.:.0);}
 else s+=hF(vec3(p.y,abs(p.x)-hX,p.z),vec3(n.y,abs(p.x)>hX?n.x*sign(p.x):0.,n.z),vec3(5.85,-.2,1.6),5.,-1.)*.25;return s;}
float hCoin(vec3 p,vec3 n){vec3 b;if(p.y<hY+.01){if(abs(p.x)>hX+.01)return .72;b=vec3(hX-abs(p.x),min(max(p.y,0.),abs(hY-p.y)),min(p.z,hH-p.z));}
 else if(p.z<6.05&&p.y<14.45)b=vec3(7.6-abs(p.x),min(p.y-12.4,14.35-p.y),min(p.z,6.02-p.z));
 else{b=vec3(7.6-abs(p.x),min(p.y-12.05,26.7-p.y),min(p.z,hC-p.z));if(p.z<4.6)b.y=min(b.y,abs(24.6-p.y)),b.x=min(b.x,abs(4.72-abs(p.x)));if(p.z<7.)b.y=min(b.y,abs(p.y-14.9));}
 b=max(b,0.);vec3 k=1.-.40*exp(-b/.5)*(1.-abs(n));return k.x*k.y*k.z;}
vec3 hLampe(vec3 p,vec3 n){vec3 s=vec3(0.);if(p.y<hY+.05){for(int i=0;i<6;i++){vec3 c=i<4?vec3((i<2?-1.:1.)*(hX-.27),(i&1)==0?3.33:8.37,3.05):vec3(i==4?-3.6:3.6,.27,3.05);vec3 d=c-p;float r=dot(d,d);d*=inversesqrt(r);float o=i<4?sign(c.x)*d.x:-d.y;s+=max(dot(n,d)*.92+.08,0.)*(.25+.75*smoothstep(-.3,.5,o))/(r+.22);}
  if(p.x>hX)for(int i=-1;i<2;i++){vec3 d=vec3(hX+3.05,5.85+float(i)*1.4,3.8)-p;float r=dot(d,d);s+=max(dot(n,d)*inversesqrt(r),0.)*2.2/(r+.4);}
  if(abs(p.x)<1.8&&p.y>1.2&&p.y<3.6)s+=max(n.z,0.)*.5*step(p.z,2.9);}
 else if(p.z<6.05&&p.y<14.9){for(int i=-1;i<2;i++){vec3 d=vec3(float(i)*6.1,13.4,5.4)-p;float r=dot(d,d);s+=(max(dot(n,d)*inversesqrt(r)*.8+.2,0.))*1.6/(r+.6);}}
 else{vec3 d=vec3(.35,19.,9.85)-p;float r=dot(d,d);s+=max(dot(n,d)*inversesqrt(r)*.85+.15,0.)*5.5/(r+1.);if(p.z<4.6&&p.y>24.6)s*=.15;else s+=(max(n.z,0.)*.10+.035*(1.-max(-n.z,0.)))*(1.+uNuit);}
 return s*vec3(1.,.91,.76);}
vec3 hE(vec3 p,vec3 n,vec3 ciel,vec3 sol,float sy){p+=n*.03;float a=hCoin(p,n),vs=clamp(sy*2.,0.,1.),cg=p.y>14.9&&(p.y<24.6||p.z>4.6)?2.2:1.45;vec3 reb=(ciel*.21+sol*.034*vs)*(1.+.5*max(-n.z,0.)*exp(-length(p.xy-vec2(0.,3.))*.12))*vec3(1.,.935,.83);
 return ciel*hJour(p,n)*mix(2.9,.7,uNuit)+reb*a*cg*mix(1.,.7,uNuit)+hLampe(p,n)*mix(1.7,2.7,uNuit)*sqrt(a);}
// ce que réfléchit une surface polie : la boîte du hall, ses baies claires et ses portes sombres
vec3 hMiroir(vec3 p,vec3 r,vec3 ciel,vec3 sol,float fl){vec3 k=vec3(1e-4);r=mix(r,vec3(1e-4),step(abs(r),k));if(abs(p.x)>hX||p.y>hY){float g=p.y>hY&&r.y>.05?smoothstep(.0,.5,r.y):0.;return ciel*(.05+.10*g)+vec3(.05)*uNuit;}float tx=((r.x>0.?hX:-hX)-p.x)/r.x,ty=((r.y>0.?hY:0.)-p.y)/r.y,tz=r.z>0.?(hH-p.z)/r.z:-p.z/r.z,t=max(min(tx,min(ty,tz)),0.);vec3 h=p+r*t,n,c=vec3(.62,.565,.475);float w=fl*(.03+.10*t);
 if(t==tz){n=vec3(0.,0.,-sign(r.z));c=r.z>0.?vec3(.055,.036,.026):vec3(.55,.52,.46);}
 else if(t==ty){n=vec3(0.,-sign(r.y),0.);if(r.y<0.){float o=0.;for(int i=0;i<2;i++){float x=hFx(i);o=max(o,hArc(vec2(h.x-x,h.z-1.29),.68,3.1,.35,w)*(1.-.35*hBat(h.x-x,.05,w)));}float d=hArc(h.xz,1.78,4.46,1.,w)*smoothstep(w,-w,h.z-4.2);vec3 l=mix(sol*.13+ciel*.24,ciel*.62,smoothstep(1.,2.2,h.z));c=c*hE(h,n,ciel,sol,1.)*.3183;return mix(c,l,max(o,d));}
  c*=1.-.55*hArq(h.xz,w);}
 else{n=vec3(-sign(r.x),0.,0.);float d=max(hArc(vec2(h.y-5.85,h.z),1.,3.35,.83,w),hArc(vec2(abs(h.y-5.85)-4.07,h.z),.45,2.2,.1,w));c=mix(c,vec3(.045,.03,.024),d);float s=hSoleil(h,vec3(0.));}
 return c*hE(h,n,ciel,sol,1.)*.3183;}
`;
const MURS=`float bx=abs(nH.x)>.7?pH.y:pH.x,rg=floor((pH.z+.02)/.365);vec2 bl=vec2((bx+h21(vec2(rg,3.))*5.)/(.86+.34*h21(vec2(rg,8.))),(pH.z+.02)/.365),ib=floor(bl),fb=fract(bl);float vt=step(abs(nH.z),.6),D=length(vWP-cameraPosition),pr=1.-smoothstep(5.,18.,D);
 float to=h21(ib+13.),gz=fbm(vec2(bx*.9,pH.z*.55)),g2=fbm(vec2(bx*4.3,pH.z*3.7)+pH.xy*.7),g3=vn(vec2(bx,pH.z)*61.+pH.yx*37.);
 vec3 c=vColor.rgb;c*=mix(1.,.93+.11*to,vt)*(.90+.18*gz)*(.94+.12*g2)*(1.+(g3-.5)*.10*pr);c=mix(c,c*vec3(1.04,.965,.86),step(.80,h21(ib+5.))*.5*vt+.35*smoothstep(.45,.75,gz));
 vec2 j2=min(fb,1.-fb)*vec2(1.,.365);float j=min(j2.x,j2.y),jw=.0028+D*.0005;c*=1.-vt*.20*pr*(1.-smoothstep(jw*.4,jw*1.5,j));
 float us=smoothstep(.56,.72,fbm(vec2(bx*1.7+4.,pH.z*1.3)))*smoothstep(2.4,.2,pH.z)*vt;c=mix(c,c*vec3(.80,.77,.72)*(.85+.3*g3),us*.55);c=mix(c,c*vec3(.74,.72,.70),smoothstep(3.8,6.2,pH.z)*.35*smoothstep(.3,.7,gz));diffuseColor.rgb=c;pR=.82;`;
const SOLS=`float D=length(vWP-cameraPosition),pr=1.-smoothstep(2.5,11.,D);vec2 q=pH.xy;vec3 c=vColor.rgb;if(c.b>c.r){float f=fbm(q*2.3),g=vn(q*vec2(46.,38.)),e=vn(q*140.);c*=(.80+.42*f)*(1.+(g-.5)*.16*pr+(e-.5)*.14*pr);c=mix(c,c*vec3(1.22,1.18,1.10),smoothstep(.55,.8,fbm(q*vec2(.9,4.))) *.5);pR=.34+.2*f;}else if(c.r>c.b*1.9){vec2 k=q/.165,i=floor(k),f=fract(k);float j=min(min(f.x,1.-f.x),min(f.y,1.-f.y))*.165;c*=(.80+.36*h21(i))*(.92+.16*fbm(q*5.));c*=1.-.45*(1.-smoothstep(.001,.004+D*.0006,j));pR=.42;}
 else{vec3 g=vec3(0.);float s=0.;for(int o=0;o<2;o++){vec2 k=q*(o==0?74.:150.),i=floor(k);vec2 f=fract(k);float m=9.;vec2 id;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++){vec2 e=vec2(a,b),h=vec2(h21(i+e),h21(i+e+31.));float d=length(e+h-f)*(1.+.9*h21(i+e+7.));if(d<m){m=d;id=i+e;}}float h=h21(id+3.);vec3 t=h<.42?vec3(1.13,1.11,1.07):h<.66?vec3(.80,.79,.78):h<.82?vec3(1.04,.92,.78):h<.90?vec3(.52,.50,.49):vec3(.97);float in_=smoothstep(.52,.40,m)*(o==0?1.:.7);g=o==0?mix(vec3(.96),t,in_):mix(g,t,in_*step(s,.5));s=in_;}
  c*=mix(vec3(1.),g,pr*.62)*(.93+.12*fbm(q*.7))*(.97+.06*fbm(q*6.));vec2 f=abs(fract(vec2((q.x)/3.157+.5,q.y/2.65))-.5);float j=min((.5-f.x)*3.157,(.5-f.y)*2.65);c*=1.-.55*(1.-smoothstep(.0012,.0035+D*.0007,j));pR=.10+.10*fbm(q*1.3)+.05*vn(q*40.)*pr;}diffuseColor.rgb=c;`;
const BOISC=`vec3 c=vColor.rgb,q=pH;float D=length(vWP-cameraPosition),pr=1.-smoothstep(3.,14.,D);bool h=pH.z>6.&&pH.y<11.8;vec2 a=h?(abs(nH.x)>.5||vColor.r<.09?vec2(q.x*9.,q.y*.8):vec2(q.y*9.,q.x*.8)):vec2((q.x+q.y)*13.,q.z*1.1);float v=fbm(a+fbm(a*.35)*2.2),f=vn(a*vec2(9.,3.));c*=(.72+.52*v)*(1.+(f-.5)*.26*pr);diffuseColor.rgb=c;pR=h?.8:.40+.18*v;`;
export function habille(m,nom,nuit){
 const v=nom==='hall_verre',o=/objet/.test(nom),c=nom==='hall_mur'?MURS:nom==='hall_sol'?SOLS:nom==='hall_mobilier'?BOISC:'diffuseColor.rgb=vColor.rgb;pR=.55;';
 m.vertexColors=true;m.metalness=0;m.roughness=.8;m.flatShading=true;m.map=m.normalMap=null;if(v){m.transparent=true;m.opacity=.16;m.depthWrite=false}
 m.onBeforeCompile=s=>{
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;').replace('#include <fog_vertex>','#include <fog_vertex>\nvWP=(modelMatrix*vec4(transformed,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vWP;\n'+BRUIT_+HALL(COTES)+'vec3 pH,nH;float pR;')
   .replace('#include <color_fragment>',`pH=hP(vWP);nH=hD(normalize(cross(dFdx(vWP),dFdy(vWP))));if(dot(hD(cameraPosition-vWP),nH)<0.)nH=-nH;{${c}}`)
   .replace('#include <roughnessmap_fragment>','float roughnessFactor=pR;')
   .replace('#include <lights_fragment_maps>',`#include <lights_fragment_maps>
   {vec3 so=vec3(0.),ls=vec3(0.,1.,0.);
   #if NUM_DIR_LIGHTS > 0
    so=directionalLights[0].color;ls=hD(normalize(transpose(mat3(viewMatrix))*directionalLights[0].direction));
   #endif
   vec3 vH=hD(normalize(vWP-cameraPosition)),k=so*max(dot(nH,ls),0.)*hSoleil(pH+nH*.004,ls);
   reflectedLight.directDiffuse=k*BRDF_Lambert(diffuseColor.rgb);reflectedLight.directSpecular=vec3(0.);
   irradiance=hE(pH,nH,lC,so,-ls.y);${v?'reflectedLight.directDiffuse*=0.;irradiance*=.2;':''}
   vec3 rf=reflect(vH,nH);${nom==='hall_sol'?'rf=normalize(rf+(vec3(vn(pH.xy*9.),vn(pH.yx*9.+4.),.5)-.5)*.012);radiance=hMiroir(pH,rf,lC,so,1.);':nom==='hall_mobilier'?'radiance=pH.z>6.&&pH.y<11.8?vec3(0.):hMiroir(pH,rf,lC,so,5.)*.9;':v?'radiance=hMiroir(pH,rf,lC,so,1.)*2.;':'radiance=irradiance*.12;'}}`)
   .replace('#include <opaque_fragment>',o?`if(vColor.r>.97&&vColor.g>.97){if(vColor.b>.985)outgoingLight=lC*mix(.52,.86,smoothstep(1.2,4.,pH.z))*(1.-.985*uNuit)+vec3(.025,.032,.055)*uNuit;else outgoingLight=vec3(1.,.94,.82)*mix(3.,4.5,uNuit);}\n#include <opaque_fragment>`:'#include <opaque_fragment>')
 };
 m.customProgramCacheKey=()=>'hall_'+nom;nuit(m,'b')}
let BRUIT_='';export const bruit=b=>{BRUIT_=b};
