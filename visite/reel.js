// Rendu réel : une seule couche de matière posée sur tous les matériaux de la ville, et un seul objectif photo en sortie.
// Les réglages viennent de la comparaison, aux mêmes points de vue, de la maquette et de photos de rue (luminances, contraste fin, teintes).
import * as T from 'three';import {ShaderPass} from 'three/addons/postprocessing/ShaderPass.js';import {Q} from './qualite.js';
// g : gain de clarté des murs, des sols, des feuillages, des objets ; d : grain fin, usure, relief, portée du détail (m) ; c : contraste, clarté du blanc, chaleur des hautes lumières, saturation
export const REEL={g:{value:new T.Vector4(1.3,.49,.95,1)},d:{value:new T.Vector4(.45,.7,.8,Q.nom==='leger'?16:38)},c:{value:new T.Vector4(1.12,1.0,1,1.06)},e:{value:1.}};
/** famille d'un matériau de la ville d'après son nom */
export const famille=n=>/^(sol|trottoir)$|^sol_|^trot|^jardin/.test(n)?'s':/pierre|rempart|relief|fac|proc|enduit|taille|calcaire/.test(n)?'m':/toit|tuile/.test(n)?'t':/mobilier|sombre|bronze|statue/.test(n)?'o':'';
const DE={f:'f',ile_f:'f',loin_arb:'f',i:'o',loin_sol:'s',ile_t:'s',loin_bat:'m'};
export const NUL=`
// calcul invalide (triangle vu par la tranche) : testé sur les bits, le compilateur ne peut pas l'effacer
bool rNul(vec3 c){return any(equal(floatBitsToUint(c)&uvec3(0x7f800000u),uvec3(0x7f800000u)));}
`;
export const REEL_P=NUL+`
uniform vec4 uRg,uRd;
float rH(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float rN(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(rH(i),rH(i+vec2(1,0)),f.x),mix(rH(i+vec2(0,1)),rH(i+vec2(1,1)),f.x),f.y);}
// relief d'une hauteur en mètres, sans tangentes
vec3 rRel(vec3 n,float h){vec3 a=dFdx(-vViewPosition),b=dFdy(-vViewPosition),r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(dFdx(h)*r1+dFdy(h)*r2);vec3 r=abs(d)*n-g;float q=dot(r,r);return q>1e-18?r*inversesqrt(q):n;}
`;
/** à poser après la couleur et le relief propres au matériau, avant la lumière */
export function reelF(nom,fam=DE[nom]??''){if(!fam)return'';const H=`{mat3 rV=transpose(mat3(viewMatrix));vec3 rW=rV*(-vViewPosition)+cameraPosition,rO=rV*normal;float rD=length(vViewPosition),rP=1.-smoothstep(uRd.w*.3,uRd.w,rD),lu=dot(diffuseColor.rgb,vec3(.30,.55,.15));`;
 if(fam==='f')return H+`diffuseColor.rgb=mix(vec3(lu),diffuseColor.rgb,.66)*vec3(1.06,1.,1.)*uRg.z;}`;
 if(fam==='m')return H+`
 vec2 q=abs(rO.x)>abs(rO.z)?rW.zy:rW.xy;float w=max(fwidth(q.x),fwidth(q.y)),a=rN(q*vec2(.55,.42)+3.),b=rN(q*vec2(2.3,1.9)+9.),co=rN(q*vec2(6.5,.55)+21.);
 float f=0.,h=0.;if(rP>0.){float c=rN(q*13.)*(1.-smoothstep(.03,.09,w)),e=rN(q*47.+5.)*(1.-smoothstep(.008,.026,w)),pi=smoothstep(.74,.90,rN(q*29.+13.))*(1.-smoothstep(.014,.04,w));f=((c-.5)*.24+(e-.5)*.26-pi*.20)*rP;h=(c*.0032+e*.0011-pi*.0030)*rP*uRd.z;}
 // ciel caché : les recoins gardent la crasse, les pans dégagés blanchissent
 float ci=lIrr(rW,rO).x,cr=(1.-smoothstep(.10,.46,ci))*(.35+.65*b);float cou=smoothstep(.60,.86,co)*smoothstep(.30,.70,a);
 vec3 t=diffuseColor.rgb;float cl=smoothstep(.10,.30,lu);t=mix(t,lu*vec3(1.08,1.,.82),.38*cl);
 t*=mix(1.,uRg.x,cl)*(1.+((a-.5)*.26+(b-.5)*.20)*uRd.y+f*uRd.x)*mix(vec3(1.),vec3(.66,.62,.56),cr*.55*uRd.y)*mix(vec3(1.),vec3(.70,.67,.62),cou*.45*uRd.y);
 diffuseColor.rgb=min(t,vec3(.86));roughnessFactor=clamp(roughnessFactor+.08*(b-.5),.05,1.);if(h!=0.)normal=rRel(normal,h);}`;
 if(fam==='s')return H+`
 vec2 q=rW.xz;float w=max(length(dFdx(q)),length(dFdy(q))),a=rN(q*.23+5.),b=rN(q*1.3+2.),hz=smoothstep(.55,.85,rO.y),g=0.,h=0.;if(rP>0.){float c=rN(q*19.)*(1.-smoothstep(.02,.06,w)),e=rH(floor(q*90.))*(1.-smoothstep(.004,.013,w));g=((c-.5)*.16+(e-.5)*.30)*rP;h=(c*.0016+e*.0010)*rP*uRd.z;}
 // traces de gomme et de pas, poussière, taches d'huile et de chewing-gum
 vec2 i=floor(q*.9),o=fract(q*.9)-.5-(vec2(rH(i+3.),rH(i+8.))-.5)*.7;float r=rH(i+17.),ta=r>.72?smoothstep(.16*r,.05,length(o*vec2(1.,.8+r))+(b-.5)*.07):0.;vec2 j=floor(q*4.3),p=fract(q*4.3)-.5;float go=step(.90,rH(j+31.))*smoothstep(.10,.06,length(p-(vec2(rH(j),rH(j+5.))-.5)*.5))*rP;
 float ci=lIrr(rW,vec3(0.,1.,0.)).x,mi=mix(.90,1.06,smoothstep(.05,.5,ci));
 float ve=smoothstep(1.02,1.25,diffuseColor.g/max(diffuseColor.r,.002));diffuseColor.rgb*=mix(vec3(1.),uRg.y*mix(vec3(1.96,1.90,1.74),vec3(1.),smoothstep(.05,.17,lu))*(1.+((a-.5)*.30+(b-.5)*.16)*uRd.y+g*uRd.x)*(1.-.30*ta*uRd.y)*(1.-.26*go*uRd.y)*mi,hz*(1.-ve))*mix(1.,uRg.z*1.15,ve);
 roughnessFactor=clamp(roughnessFactor-.16*ta+.06*(b-.5),.08,1.);if(h!=0.&&hz>.5)normal=rRel(normal,h);}`;
 if(fam==='t')return H+`float a=rN(rW.xz*.6),b=rN(rW.xz*3.1+rW.y);diffuseColor.rgb*=.94*(1.+((a-.5)*.34+(b-.5)*.24)*uRd.y);}`;
 return H+`if(rP>0.){vec2 q=vec2(rW.x+rW.z,rW.y);float b=rN(q*vec2(5.,2.2)),c=rN(q*31.)*(1.-smoothstep(.01,.03,fwidth(q.y)));diffuseColor.rgb*=uRg.w*(1.+((b-.5)*.22+(c-.5)*.14)*rP*uRd.y);roughnessFactor=clamp(roughnessFactor+.16*(b-.5)*rP,.05,1.);}}`}
export function brancheR(s){s.uniforms.uRg=REEL.g;s.uniforms.uRd=REEL.d}
// ---------- objectif : réponse d'un capteur. Partie droite au milieu, pied doux dans l'ombre, épaule qui laisse blanchir un mur en plein soleil
export class Objectif extends ShaderPass{constructor(U){super({uniforms:{tDiffuse:{value:null},ex:{value:1},uC:REEL.c,uE:REEL.e,nu:U.nuit},vertexShader:'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:`varying vec2 vUv;uniform sampler2D tDiffuse;uniform float ex,nu,uE;uniform vec4 uC;
 // courbe de Uchimura : maximum 1, pente a, début linéaire m, longueur l, pied c
 vec3 courbe(vec3 x,float a){const float m=.20,l=.34,c=1.28;float P=uC.y,l0=(P-m)*l/a,S0=m+l0,S1=m+a*l0,C2=a*P/(P-S1);vec3 w0=1.-smoothstep(vec3(0.),vec3(m),x),w2=step(vec3(m+l0),x),w1=1.-w0-w2;vec3 t=m*pow(max(x,0.)/m,vec3(c)),s=P-(P-S1)*exp(-C2*(x-S0)/P),L=m+a*(x-m);return t*w0+L*w1+s*w2;}
 void main(){vec3 c=max(texture2D(tDiffuse,vUv).rgb,0.)*ex*uE;float y=dot(c,vec3(.2126,.7152,.0722));
  // une lumière très forte perd sa couleur avant de saturer
  c=mix(c,vec3(y),smoothstep(1.2,9.,y)*.55);c=max(mix(vec3(y),c,uC.w),0.);
  vec3 a=courbe(c,uC.x);float l=dot(a,vec3(.2126,.7152,.0722));a*=mix(vec3(1.),mix(vec3(.955,.99,1.06),vec3(1.022,1.004,.955),smoothstep(.04,.62,l)),uC.z*(1.-.6*nu));
  a=clamp(a,0.,1.);gl_FragColor=vec4(mix(a*12.92,1.055*pow(a,vec3(1./2.4))-.055,step(.0031308,a)),1.);}`})}
 render(r,W,R,d,m){this.uniforms.ex.value=r.toneMappingExposure;super.render(r,W,R,d,m)}}
