// Affichage d'un relevé 3DGS dans la visite : tri en tâche de fond, test de profondeur contre la maquette, teinte selon l'heure.
import * as T from 'three';
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const OUVRIER=`
let P=null,n=0,bas=null,cle=null,cpt=null,tour=0,arret=null;
const dort=t=>new Promise(f=>setTimeout(f,t));
// téléchargement suivi : l'avancement remonte, une coupure relance (6 essais, de plus en plus espacés), une nouvelle demande annule la précédente
async function lit(url,j){for(let k=0;;k++){const A=arret=new AbortController();let garde=0;try{const veille=()=>{clearTimeout(garde);garde=setTimeout(()=>A.abort(),25000)};veille();const r=await fetch(url,{signal:A.signal});if(!r.ok)throw Error(r.status);const N=+r.headers.get('content-length')||0;let a=0,vu=0;
  const c=new TransformStream({transform(x,s){veille();a+=x.byteLength;const t=N?Math.min(99,Math.round(100*a/N)):0;if(t!==vu){vu=t;postMessage({pc:t,j})}s.enqueue(x)}});const b=await new Response(r.body.pipeThrough(c).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();clearTimeout(garde);return b}
 catch(e){clearTimeout(garde);if(j!==tour)return null;const fin=k>=5;postMessage({err:String(e.message||e),fin,j});if(fin)return null;await dort(1200*2**k);if(j!==tour)return null}}}
onmessage=async e=>{const d=e.data;if(d.url){const j=tour=d.j;arret?.abort();const b=await lit(d.url,j);if(!b||j!==tour)return;const h=new Uint32Array(b,0,2);n=h[0];const nb=h[1],K=new Float32Array(b,8,nb*12);let o=8+nb*48;
  const pl=k=>{const a=new Uint8Array(b,o,k);o+=k;return a},qp=pl(3*n),qs=pl(3*n),qq=pl(3*n),im=pl(n),co=pl(3*n),al=pl(n);
  P=d.g?null:new Float32Array(3*n);const L=4096,H=Math.ceil(2*n/L),X=new Uint32Array(L*H*4),F=new Float32Array(X.buffer),f1=new Float32Array(1),u1=new Uint32Array(f1.buffer);
  const demi=v=>{f1[0]=v;const x=u1[0],s=x>>>16&0x8000,m=x&0x7fffff,p=x>>>23&255;if(p<103)return s;if(p<113)return s|((m|0x800000)>>(126-p));if(p>142)return s|0x7bff;return s|(p-112)<<10|m>>13};
  for(let i=0;i<n;i++){const k=(i>>8)*12,v=j=>K[k+j]+(K[k+3+j]-K[k+j])*qp[i+j*n]/255,w=j=>Math.exp(K[k+6+j]+(K[k+9+j]-K[k+6+j])*qs[i+j*n]/255);const x=v(0),y=v(1),z=v(2);if(P){P[3*i]=x;P[3*i+1]=y;P[3*i+2]=z}
   const a0=(qq[i]/255-.5)*1.41421356,a1=(qq[i+n]/255-.5)*1.41421356,a2=(qq[i+2*n]/255-.5)*1.41421356,g=Math.sqrt(Math.max(0,1-a0*a0-a1*a1-a2*a2)),m=im[i];const qw=m===0?g:a0,qx=m===1?g:m===0?a0:a1,qy=m===2?g:m<2?a1:a2,qz=m===3?g:a2;
   const s0=w(0),s1=w(1),s2=w(2);const r00=(1-2*(qy*qy+qz*qz))*s0,r01=2*(qx*qy-qw*qz)*s1,r02=2*(qx*qz+qw*qy)*s2,r10=2*(qx*qy+qw*qz)*s0,r11=(1-2*(qx*qx+qz*qz))*s1,r12=2*(qy*qz-qw*qx)*s2,r20=2*(qx*qz-qw*qy)*s0,r21=2*(qy*qz+qw*qx)*s1,r22=(1-2*(qx*qx+qy*qy))*s2;
   const o8=i*8;F[o8]=x;F[o8+1]=y;F[o8+2]=z;X[o8+3]=co[i]|co[i+n]<<8|co[i+2*n]<<16|al[i]<<24;X[o8+4]=demi(16*(r00*r00+r01*r01+r02*r02))|demi(16*(r00*r10+r01*r11+r02*r12))<<16;X[o8+5]=demi(16*(r00*r20+r01*r21+r02*r22))|demi(16*(r10*r10+r11*r11+r12*r12))<<16;X[o8+6]=demi(16*(r10*r20+r11*r21+r12*r22))|demi(16*(r20*r20+r21*r21+r22*r22))<<16}
  bas=null;if(P){cle=new Uint16Array(n);cpt=new Uint32Array(65537)}postMessage({n,L,H,X,j},[X.buffer]);return}
 if(!P)return;
 // tri par profondeur : du plus loin au plus proche, seulement ce qui est devant
 const [vx,vy,vz,vd]=d.v,O=new Uint32Array(d.b?.byteLength===n*4?d.b:new ArrayBuffer(n*4)),A=65535/Math.log(220/.15+1),lo=Math.log;cpt.fill(0);let m=0;if(!bas)bas=new Uint32Array(n);
 for(let i=0,j=0;i<n;i++,j+=3){const z=vx*P[j]+vy*P[j+1]+vz*P[j+2]+vd;if(z<.12)continue;if(d.f){const l=d.f*z+1.2;const r=d.r[0]*P[j]+d.r[1]*P[j+1]+d.r[2]*P[j+2]+d.r[3],u=d.u[0]*P[j]+d.u[1]*P[j+1]+d.u[2]*P[j+2]+d.u[3];if(r>l||r<-l||u>l||u<-l)continue}let k=65535-(lo(z*6.6667+1)*A|0);if(k<0)k=0;cle[m]=k;bas[m++]=i;cpt[k+1]++}
 for(let k=0;k<65536;k++)cpt[k+1]+=cpt[k];for(let i=0;i<m;i++)O[cpt[cle[i]]++]=bas[i];postMessage({o:O,m},[O.buffer])};`;
export class Parc extends Pass{
 constructor(U){super();this.U=U;this.needsSwap=true;this.enabled=false;this.op=0;this.pret=false;this.occupe=true;this.der=new T.Matrix4();this.der.elements[0]=9;this.stock=[];this.j=0;this.pc=null;this.etat='';this.neuf=null;
  this.w=new Worker(URL.createObjectURL(new Blob([OUVRIER],{type:'text/javascript'})));this.w.onmessage=e=>this.recu(e.data);this.w.onerror=e=>console.info('parc 3DGS absent',e.message);
  this.rt=new T.WebGLRenderTarget(4,4,{depthBuffer:false});this.sc=new T.Scene();this.un={tS:{value:null},tD:{value:null},V:{value:new T.Matrix4()},P:{value:new T.Matrix4()},iP:{value:new T.Matrix4()},rs:{value:new T.Vector2()},ech:{value:1},foc:{value:new T.Vector2()},op:{value:0},teinte:{value:new T.Color(1,1,1)},uNuit:U.nuit,uLam:U.lam,uLamB:U.lamB,uCam:{value:new T.Vector3()}};
  this.qc=new FullScreenQuad(new T.ShaderMaterial({uniforms:{tA:{value:null},tB:{value:null}},depthTest:false,depthWrite:false,vertexShader:'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',fragmentShader:'varying vec2 u;uniform sampler2D tA,tB;void main(){vec4 a=texture2D(tA,u),b=texture2D(tB,u);gl_FragColor=vec4(a.rgb*(1.-b.a)+b.rgb,1.);}'}))}
 // garde : le relevé déjà affiché reste en place jusqu'à ce que le suivant soit prêt (version légère, puis complète)
 charger(url,garde=false){if(!garde){this.pret=false;this.occupe=true;this.trie=false;this.op=0;this.vieux=null;this.stock.length=0;this.ote();this.neuf=null}this.pc=0;this.etat='charge';this.w.postMessage({url:new URL(url,location.href).href,j:++this.j,g:!!this.gpu})}
 // le moteur WebGPU prend la suite, avec ce qui est déjà chargé
 confie(g){this.gpu=g;const t=this.neuf?.t??this.un.tS.value,n=this.n;this.neuf=null;this.stock.length=0;this.vieux=null;if(t){const d=t.image.data;this.ote();g.charge(d,n);this.pret=this.trie=true;this.occupe=false}}
 ote(){for(const o of[...this.sc.children]){o.removeFromParent();o.geometry.dispose();o.material.dispose()}this.gpu?.vide();this.un.tS.value?.dispose();this.un.tS.value=null}
 recu(d){if(d.j!==undefined&&d.j!==this.j)return;if(d.pc!==undefined){this.pc=d.pc;this.etat='charge';return}if(d.err){this.etat=d.fin?'panne':'reprise';console.info('relevé 3D : '+d.err+(d.fin?'':', nouvel essai'));return}if(d.X){this.etat='pret';if(this.gpu){this.n=d.n;this.gpu.charge(d.X,d.n);this.pret=this.trie=true;this.occupe=false;return}const t=new T.DataTexture(d.X,d.L,d.H,T.RGBAIntegerFormat,T.UnsignedIntType);t.internalFormat='RGBA32UI';t.minFilter=t.magFilter=T.NearestFilter;t.needsUpdate=true;this.n=d.n;
   const g=new T.InstancedBufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array([-1.75,-1.75,0,1.75,-1.75,0,1.75,1.75,0,-1.75,1.75,0]),3));g.setIndex([0,1,2,0,2,3]);const at=new T.InstancedBufferAttribute(new Uint32Array(d.n),1);at.gpuType=T.IntType;at.setUsage(T.DynamicDrawUsage);g.setAttribute('ordre',at);g.instanceCount=0;
   const m=new T.ShaderMaterial({uniforms:this.un,transparent:true,side:T.DoubleSide,depthTest:false,depthWrite:false,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor,blendSrcAlpha:T.OneFactor,blendDstAlpha:T.OneMinusSrcAlphaFactor,vertexShader:`precision highp usampler2D;
uniform usampler2D tS;uniform mat4 V,P;uniform vec2 rs,foc;uniform float op,uNuit;uniform vec3 teinte,uCam;uniform sampler2D uLam;uniform vec4 uLamB;in uint ordre;out vec2 q;flat out vec4 c;flat out float zc;
void main(){int i=int(ordre)*2;uvec4 a=texelFetch(tS,ivec2(i&4095,i>>12),0);vec3 w=uintBitsToFloat(a.xyz);vec4 v=V*vec4(w,1.),p=P*v;gl_Position=vec4(0.,0.,2.,1.);if(v.z>-.12)return;
 uvec4 b=texelFetch(tS,ivec2((i+1)&4095,(i+1)>>12),0);vec2 u=unpackHalf2x16(b.x),d=unpackHalf2x16(b.y),e=unpackHalf2x16(b.z);mat3 C=mat3(u.x,u.y,d.x,u.y,d.y,e.x,d.x,e.x,e.y)/16.;
 mat3 J=mat3(foc.x/v.z,0.,0.,0.,foc.y/v.z,0.,-foc.x*v.x/(v.z*v.z),-foc.y*v.y/(v.z*v.z),0.);mat3 W=transpose(mat3(V))*mat3(J[0].x,J[1].x,J[2].x,J[0].y,J[1].y,J[2].y,0.,0.,0.);mat3 S=transpose(W)*C*W;
 float k=S[0][0]+.35,l=S[1][1]+.35,o=S[0][1],mi=(k+l)*.5,r=length(vec2((k-l)*.5,o)),l1=mi+r,l2=max(mi-r,.1);vec2 dg=abs(o)<1e-6?(k>=l?vec2(1.,0.):vec2(0.,1.)):normalize(vec2(o,l1-k));vec2 A=min(sqrt(2.*l1),900.)*dg,B=min(sqrt(2.*l2),900.)*vec2(dg.y,-dg.x);
 vec4 co=vec4(uvec4(a.w,a.w>>8,a.w>>16,a.w>>24)&255u)/255.;co.a*=op;if(co.a<.008)return;co.rgb*=teinte;
 if(uNuit>0.){vec2 h=(w.xz-uLamB.xy)/uLamB.zw;vec4 t=texture(uLam,h);float y=t.g*128.-16.;co.rgb+=vec4(uvec4(a.w,a.w>>8,a.w>>16,0u)&255u).rgb/255.*vec3(1.,.72,.42)*min(t.r*2.4,.8)*exp(-max(w.y-y,0.)*.22)*uNuit;}
 c=co;q=position.xy;zc=-v.z;gl_Position=vec4(p.xy/p.w+(q.x*A+q.y*B)*2./rs,0.,1.);}`,fragmentShader:`uniform sampler2D tD;uniform mat4 iP;uniform float ech;in vec2 q;flat in vec4 c;flat in float zc;
void main(){float r=dot(q,q);if(r>3.0625)discard;float d=texelFetch(tD,ivec2(gl_FragCoord.xy*ech),0).r;vec4 h=iP*vec4(0.,0.,d*2.-1.,1.);float zs=-h.z/h.w,a=c.a*(exp(-r)-.0468)*1.049*smoothstep(-.10,.12,zs-zc+.06);if(a<.004)discard;gl_FragColor=vec4(c.rgb*a,a);}`});
   const o=new T.Mesh(g,m);o.frustumCulled=false;this.neuf={o,g,at,t};this.stock.length=0;this.vieux=null;this.pret=true;this.occupe=false;this.der.elements[0]=9;return}
  if(this.neuf){const k=this.neuf;this.neuf=null;this.ote();this.un.tS.value=k.t;this.at=k.at;this.g=k.g;this.sc.add(k.o)}
  this.at.array=d.o;this.at.clearUpdateRanges();this.at.addUpdateRange(0,d.m);this.at.needsUpdate=true;this.g.instanceCount=d.m;if(this.vieux)this.stock.push(this.vieux);this.vieux=d.o.buffer;this.occupe=false;this.trie=true}
 trier(cam){if(this.gpu){this.trie=this.pret;return}if(!this.pret||this.occupe)return;const V=cam.matrixWorldInverse.elements,D=this.der.elements;let e=0;for(let i=0;i<12;i++)e+=Math.abs(V[i]-D[i]);const p=Math.hypot(V[12]-D[12],V[13]-D[13],V[14]-D[14]);if(e<.03&&p<.06)return;this.der.copy(cam.matrixWorldInverse);this.occupe=true;const b=this.stock.pop();
  const f=Math.max(1/cam.projectionMatrix.elements[0],1/cam.projectionMatrix.elements[5])*1.35;this.w.postMessage({v:[-V[2],-V[6],-V[10],-V[14]],r:[V[0],V[4],V[8],V[12]],u:[V[1],V[5],V[9],V[13]],f,b},b?[b]:[])}
 setSize(w,h){this.w0=w;this.h0=h;this.taille(this.ech??1)}
 // définition réduite sur les machines lentes ; ech = rapport à la profondeur lue
 taille(e){this.ech=e;const w=Math.ceil(this.w0*e),h=Math.ceil(this.h0*e);this.rt.setSize(w,h);this.un.rs.value.set(w,h);this.un.ech.value=1/e}
// à appeler tant que la profondeur de la maquette est encore lisible
 dessine(r,prof){if(!this.enabled||!this.pret)return;const c=this.cam,u=this.un;c.updateMatrixWorld();u.V.value.copy(c.matrixWorldInverse);u.P.value.copy(c.projectionMatrix);u.iP.value.copy(c.projectionMatrixInverse);u.tD.value=prof;u.op.value=this.op;const s=u.rs.value;u.foc.value.set(c.projectionMatrix.elements[0]*s.x*.5,c.projectionMatrix.elements[5]*s.y*.5);
  const ac=r.autoClear,cc=new T.Color();r.getClearColor(cc);const ca=r.getClearAlpha();r.setRenderTarget(this.rt);r.setClearColor(0,0);r.clear(true,false,false);r.autoClear=false;r.render(this.sc,c);r.autoClear=ac;r.setClearColor(cc,ca)}
 render(r,W,R){
  this.qc.material.uniforms.tA.value=R.texture;this.qc.material.uniforms.tB.value=this.rt.texture;r.setRenderTarget(this.renderToScreen?null:W);this.qc.render(r)}}
