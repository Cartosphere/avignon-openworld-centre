// Lumière indirecte précalculée (ciel visible et rebond du soleil), reflets de rue et intérieurs derrière les vitres
import * as T from 'three';
const gz=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()};
export const L={ciel:{value:null},a:{value:null},b:{value:null},m:{value:0},sol:{value:null},bo:{value:new T.Vector4()},di:{value:new T.Vector4()},rep:{value:new T.Vector3()},es:{value:new T.Color()},on:{value:0},cube:{value:null},pc:{value:new T.Vector3()},pr:{value:0}};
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
  irradiance+=lC*lI.x+(uLe*lI.y*1.3+lC*.22*(1.-lI.x))*vec3(.50,.44,.36);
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
 return{async heure(h){const H=J.heures,n=++jeton;let i=0;while(i<H.length-2&&h>H[i+1])i++;const m=Math.min(1,Math.max(0,(h-H[i])/(H[i+1]-H[i]))),[a,b]=await Promise.all([vol(i),vol(i+1)]);if(n!==jeton)return;L.a.value=a;L.b.value=b;L.m.value=m;L.on.value=1},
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
vec3 vPiece(float hz,float mag,out float prof){vec3 d=normalize(vWp-cameraPosition);vec3 v=vec3(dot(d,vTg),d.y,max(1e-3,-dot(d,vNo)));float W=mag>.5?max(vDi.x,2.6)*1.25:3.4,H=mag>.5?max(vDi.y,2.6):2.7,D=mag>.5?3.2+hz*2.5:3.6;vec3 o=vec3(vQ.x*vDi.x,vQ.y*vDi.y+(mag>.5?.0:.55),0.);
 vec3 a=vec3(((v.x>0.?W:-W)*.5-o.x)/v.x,((v.y>0.?H:-.05)-o.y)/v.y,D/v.z);float t=min(a.x,min(a.y,a.z));vec3 q=o+v*t;prof=t;vec3 c;
 vec3 mur=mix(vec3(.62,.58,.52),mix(vec3(.50,.36,.25),vec3(.34,.37,.38),step(.66,fract(hz*7.))),step(.4,fract(hz*3.7)));
 if(t==a.y)c=v.y>0.?vec3(.70)+smoothstep(.16,.10,length(fract(q.xz*.8)-.5))*6.*mag:mix(vec3(.30,.21,.14),vec3(.40,.39,.37),step(.5,hz))*(.8+.3*vn(vec2(q.x*9.,q.z*1.2)));
 else{vec2 u=t==a.z?vec2(q.x,q.y):vec2(q.z,q.y);c=mur*(.92+.12*vn(u*3.));
  if(mag>.5&&u.y<2.15){vec2 e=vec2(u.x/.9,u.y/.43),i=floor(e),f=fract(e);float mt=step(.05,f.x)*step(f.x,.95);c=mix(mur*.45,mur*.30,mt);float n=5.+floor(h21(i+hz)*5.),k=floor(f.x*n),s=h21(vec2(i.x*17.+k,i.y*3.+hz*9.)),g=.42+.45*s;if(f.y<g&&f.y>.06&&s>.16&&fract(f.x*n)>.08){vec3 p=.5+.5*cos(6.283*(vec3(.02,.12,.24)+h21(vec2(i.y+hz,floor(i.x+hz*4.)))*.8+s*.22));c=mix(vec3(dot(p,vec3(.33))),p,.45)*(.45+.55*smoothstep(0.,g,f.y));}if(f.y<.06)c=vec3(.50,.42,.32);}}
 return c*(mag>.5?mix(1.,.5,t/9.)*(.55+.45*smoothstep(-.2,2.4,q.y)):exp(-q.z*.75)*.75);}
`;
export class Sonde{constructor(sc){this.sc=sc;this.rt=new T.WebGLCubeRenderTarget(256,{type:T.HalfFloatType,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});this.vide=new T.WebGLCubeRenderTarget(4);this.cc=new T.CubeCamera(.4,2500,this.rt);this.sc.add(this.cc);this.p=new T.Vector3(1e9,0,0);L.cube.value=this.rt.texture;this.f=0}
 // la rue autour du visiteur est refilmée quand il a avancé de quelques mètres
 suit(rd,p,cache,force){if(!force&&p.distanceTo(this.p)<7)return;this.p.copy(p);this.cc.position.copy(p).y+=1.4;this.cc.updateMatrixWorld();const v=cache.map(o=>o.visible),a=rd.shadowMap.autoUpdate,n=rd.shadowMap.needsUpdate,tm=rd.toneMapping;rd.shadowMap.autoUpdate=false;rd.shadowMap.needsUpdate=false;rd.toneMapping=T.NoToneMapping;L.cube.value=this.vide.texture;L.pr.value=0;for(const o of cache)o.visible=false;this.cc.update(rd,this.sc);cache.forEach((o,i)=>o.visible=v[i]);rd.shadowMap.autoUpdate=a;rd.shadowMap.needsUpdate=n;rd.toneMapping=tm;L.cube.value=this.rt.texture;L.pc.value.copy(this.cc.position);L.pr.value=1}}
