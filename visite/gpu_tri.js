// Tri par la carte graphique : paquets de 128 triangles, instances et feuilles sont gardés ou écartés par calcul (champ, dos, caché), sans passer par JavaScript.
import * as T from 'three';
/** réserve d'emplacements contigus */
export class Tas{constructor(n){this.n=n;this.L=[[0,n]];this.pris=0}
 prend(k){for(let i=0;i<this.L.length;i++){const e=this.L[i];if(e[1]>=k){const o=e[0];e[0]+=k;e[1]-=k;if(!e[1])this.L.splice(i,1);this.pris+=k;return o}}return-1}
 rend(o,k){this.pris-=k;let i=0;while(i<this.L.length&&this.L[i][0]<o)i++;this.L.splice(i,0,[o,k]);for(const j of[i,i-1])if(j>=0&&j+1<this.L.length&&this.L[j][0]+this.L[j][1]===this.L[j+1][0]){this.L[j][1]+=this.L[j+1][1];this.L.splice(j+1,1)}}
 grandit(n){const o=this.n;this.n=n;this.pris+=n-o;this.rend(o,n-o)}}
/** tampon qui grandit en gardant son contenu */
export class Reserve{constructor(D,octets,u,nom){this.D=D;this.u=u|GPUBufferUsage.COPY_DST|GPUBufferUsage.COPY_SRC;this.nom=nom;this.v=0;this.b=D.createBuffer({size:octets,usage:this.u,label:nom})}
 assez(o,juste){if(o<=this.b.size)return false;const n=this.D.createBuffer({size:Math.ceil(Math.max(o*(juste?1:this.b.size>8e6?1.1:1.6))/256)*256,usage:this.u,label:this.nom}),e=this.D.createCommandEncoder();e.copyBufferToBuffer(this.b,0,n,0,this.b.size);this.D.queue.submit([e.finish()]);this.b.destroy();this.b=n;this.v++;return true}
 ecrit(o,d){this.D.queue.writeBuffer(this.b,o,d.buffer,d.byteOffset,d.byteLength)}}
const COMMUN=`struct Vue{pl:array<vec4f,6>,pv:mat4x4f,vp:mat4x4f,oeil:vec4f,pj:vec4f,opt:vec4u,dens:vec4f};
@group(0) @binding(0) var<uniform> v:Vue;@group(0) @binding(1) var hz:texture_2d<f32>;
fn champ(c:vec3f,r:f32)->bool{for(var i=0;i<6;i++){if(dot(v.pl[i].xyz,c)+v.pl[i].w< -r){return false;}}return true;}
// caché : la sphère, élargie, est derrière la profondeur la plus lointaine de l'image précédente sur toute son emprise
fn cache(c:vec3f,r0:f32)->bool{if(v.opt.x==0u){return false;}let r=r0+.25;let q=(v.pv*vec4f(c,1.)).xyz;let z=-q.z-r;if(z<.3){return false;}let e=vec2f(v.pj.x,v.pj.y)*r/z;let p=vec2f(v.pj.x*q.x,v.pj.y*q.y)/(-q.z);let a=(p-e)*.5+.5;let b=(p+e)*.5+.5;if(any(a<vec2f(0.))||any(b>vec2f(1.))){return false;}
 let d0=vec2f(textureDimensions(hz,0));let s=(b-a)*d0;let n=i32(ceil(log2(max(max(s.x,s.y),1.))));let m=i32(textureNumLevels(hz));if(n>=m){return false;}let d=textureDimensions(hz,n);/* case comptée depuis la pleine définition : avec des tailles impaires, « position x taille réduite » tombe une case à côté */let i0=min(vec2u(a*d0)>>vec2u(u32(n)),d-1u);let i1=min(vec2u(b*d0)>>vec2u(u32(n)),d-1u);
 let f=max(max(textureLoad(hz,i0,n).r,textureLoad(hz,i1,n).r),max(textureLoad(hz,vec2u(i0.x,i1.y),n).r,textureLoad(hz,vec2u(i1.x,i0.y),n).r));return ((v.pj.z*(-z)+v.pj.w)/z)*.5+.5>f;}
`;
const PAQ=COMMUN+`struct Pq{s:vec4f,k:vec4f,i0:u32,n:u32,bv:u32,g:u32,o:u32,p0:u32,p1:u32,p2:u32};struct Ar{n:atomic<u32>,i:u32,f:u32,b:u32,z:u32};
@group(1) @binding(0) var<storage,read> pq:array<Pq>;@group(1) @binding(1) var<storage,read> ix:array<u32>;@group(1) @binding(2) var<storage,read> vu:array<u32>;@group(1) @binding(3) var<storage,read_write> ar:array<Ar>;@group(1) @binding(4) var<storage,read_write> so:array<u32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3u){let i=id.x+id.y*65535u*64u;if(i>=v.opt.y){return;}let p=pq[i];if(p.n==0u||vu[p.o]==0u){return;}if((vu[p.o]&v.opt.w)==0u){return;}if(!champ(p.s.xyz,p.s.w)){return;}
 if(v.opt.z==1u&&p.k.w<1.5){let d=p.s.xyz-v.oeil.xyz;if(dot(d,p.k.xyz)>=p.k.w*length(d)+p.s.w){return;}}if(cache(p.s.xyz,p.s.w)){return;}
 let o=atomicAdd(&ar[p.g].n,p.n)+ar[p.g].f;for(var k=0u;k<p.n;k++){so[o+k]=ix[p.i0+k]+p.bv;}}`;
const INS=COMMUN+`struct In{a:vec4f,b:vec4f,c:vec4f,r:f32,g:f32,l:f32,t:u32};struct Ty{s:vec4f,port:f32,so:u32,om:u32,p:u32};struct Ar{n:u32,i:atomic<u32>,f:u32,b:u32,z:u32};
@group(1) @binding(0) var<storage,read> li:array<In>;@group(1) @binding(1) var<storage,read> ty:array<Ty>;@group(1) @binding(2) var<storage,read_write> ar:array<Ar>;@group(1) @binding(3) var<storage,read_write> sm:array<vec4f>;@group(1) @binding(4) var<storage,read_write> sc:array<f32>;
@compute @workgroup_size(64) fn main(@builtin(global_invocation_id) id:vec3u){let i=id.x+id.y*65535u*64u;if(i>=v.opt.y){return;}let e=li[i];if(e.t==0xffffffffu){return;}let t=ty[e.t];if((t.om&v.opt.w)==0u){return;}let s=vec4f(t.s.xyz,1.);let c=vec3f(dot(e.a,s),dot(e.b,s),dot(e.c,s));if(distance(c.xz,v.oeil.xz)>t.port){return;}
 let r=t.s.w*sqrt(max(max(e.a.x*e.a.x+e.b.x*e.b.x+e.c.x*e.c.x,e.a.y*e.a.y+e.b.y*e.b.y+e.c.y*e.c.y),e.a.z*e.a.z+e.b.z*e.b.z+e.c.z*e.c.z));if(!champ(c,r)||cache(c,r)){return;}
 let o=atomicAdd(&ar[t.p].i,1u)+t.so;sm[o*4u]=vec4f(e.a.x,e.b.x,e.c.x,0.);sm[o*4u+1u]=vec4f(e.a.y,e.b.y,e.c.y,0.);sm[o*4u+2u]=vec4f(e.a.z,e.b.z,e.c.z,0.);sm[o*4u+3u]=vec4f(e.a.w,e.b.w,e.c.w,1.);sc[o*3u]=e.r;sc[o*3u+1u]=e.g;sc[o*3u+2u]=e.l;}`;
const FEU=COMMUN+`struct Fe{p:vec4f,q:u32,c:u32,z0:u32,z1:u32};struct Ar{n:u32,i:atomic<u32>,f:u32,b:u32,z:u32};
@group(1) @binding(0) var<storage,read> fe:array<Fe>;@group(1) @binding(1) var<storage,read> lo:array<vec2u>;@group(1) @binding(2) var<storage,read_write> ar:array<Ar>;@group(1) @binding(3) var<storage,read_write> sp:array<vec4f>;@group(1) @binding(4) var<storage,read_write> sq:array<vec2u>;@group(1) @binding(5) var<storage,read> re:array<u32>;
@compute @workgroup_size(64) fn main(@builtin(workgroup_id) w:vec3u,@builtin(local_invocation_index) k:u32){let l=lo[w.x];if(k>=(l.y&255u)){return;}let g=l.y>>8u;let e=fe[l.x+k];let d=v.dens.x*v.dens.w*max(v.dens.z,min(1.,v.dens.y/max(distance(e.p.xyz,v.oeil.xyz),1.)));if(f32(e.c>>24u)/255.>d*1.001){return;}
 let r=e.p.w*.75*pow(d,-.43);if(!champ(e.p.xyz,r)||cache(e.p.xyz,r)){return;}let n=atomicAdd(&ar[g].i,1u);if(n>=re[g*2u+1u]){return;}let o=re[g*2u]+n;sp[o]=e.p;sq[o]=vec2u(e.q,e.c);}`;
const PYR=`@group(0) @binding(0) var a:texture_depth_2d;@group(0) @binding(1) var b:texture_storage_2d<r32float,write>;
@compute @workgroup_size(8,8) fn main(@builtin(global_invocation_id) i:vec3u){let d=textureDimensions(b);if(any(i.xy>=d)){return;}let s=textureDimensions(a);var m=0.;let p=i.xy*2u;let q=vec2u(select(1u,2u,i.x==d.x-1u),select(1u,2u,i.y==d.y-1u));for(var y=0u;y<=q.y;y++){for(var x=0u;x<=q.x;x++){m=max(m,textureLoad(a,min(p+vec2u(x,y),s-1u),0));}}textureStore(b,i.xy,vec4f(m));}`;
export function tri(D){const B=GPUBufferUsage,S=B.STORAGE,mk=(n,u,o=65536)=>new Reserve(D,o,u,n);
 const LV=D.createBindGroupLayout({entries:[{binding:0,visibility:4,buffer:{type:'uniform'}},{binding:1,visibility:4,texture:{sampleType:'unfilterable-float'}}]}),lay=t=>D.createBindGroupLayout({entries:t.map((x,i)=>({binding:i,visibility:4,buffer:{type:x?'storage':'read-only-storage'}}))}),pipe=(c,l)=>D.createComputePipeline({layout:D.createPipelineLayout({bindGroupLayouts:[LV,l]}),compute:{module:D.createShaderModule({code:c})}});
 const lP=lay([0,0,0,1,1]),lI=lay([0,0,1,1,1]),lF=lay([0,0,1,1,1,0]),pP=pipe(PAQ,lP),pI=pipe(INS,lI),pF=pipe(FEU,lF);
 const py=c=>D.createComputePipeline({layout:'auto',compute:{module:D.createShaderModule({code:c})}}),p0=py(PYR),p1=py(PYR.replace('texture_depth_2d','texture_2d<f32>').replace('textureLoad(a,min(p+vec2u(x,y),s-1u),0)','textureLoad(a,min(p+vec2u(x,y),s-1u),0).r'));
 const o={lP,lI,lF,
  // paquets
  pq:mk('paquets',S,1<<20),ix:mk('indices',S,1<<22),vu:mk('visibles',S,1<<15),arP:mk('ordres paquets',S|B.INDIRECT),soP:mk('sortie indices',S|B.INDEX,1<<22),
  // instances
  li:mk('instances',S,1<<20),ty:mk('types',S,1<<15),arI:mk('ordres instances',S|B.INDIRECT),smI:mk('matrices',S|B.VERTEX,1<<20),scI:mk('couleurs',S|B.VERTEX,1<<18),
  // feuilles
  fe:mk('feuilles',S,1<<20),los:[0,1,2].map(i=>mk('lots'+i,S)),arF:mk('ordres feuilles',S|B.INDIRECT),spF:mk('feuilles P',S|B.VERTEX,1<<20),sqF:mk('feuilles Q',S|B.VERTEX,1<<19),reF:mk('régions',S,256),
  nP:0,nI:0,nF:0};
 const GR=new Map(),gr=(l,...R)=>{const k=R[1].nom,v=R.map(r=>r.v).join();let e=GR.get(k);if(e?.v!==v)GR.set(k,e={v,g:D.createBindGroup({layout:l,entries:R.map((r,i)=>({binding:i,resource:{buffer:r.b}}))})});return e.g};
 const vide=D.createTexture({size:[1,1],format:'r32float',usage:GPUTextureUsage.TEXTURE_BINDING}).createView(),vues=[0,1,2,3].map(()=>({b:D.createBuffer({size:352,usage:B.UNIFORM|B.COPY_DST}),a:new Float32Array(88),g:null}));
 let hz=null,prec=null;const fr=new T.Frustum(),pv=new T.Matrix4();
 o.pyramide=vp=>{const{width:w,height:h}=vp;if(hz?.w===w&&hz.h===h&&hz.s===vp)return;hz?.t.destroy();const W=w>>1,H=h>>1,n=Math.floor(Math.log2(Math.max(W,H)))+1,t=D.createTexture({size:[W,H],mipLevelCount:n,format:'r32float',usage:GPUTextureUsage.TEXTURE_BINDING|GPUTextureUsage.STORAGE_BINDING}),v=i=>t.createView({baseMipLevel:i,mipLevelCount:1});hz={t,w,h,s:vp,n,W,H,vue:t.createView(),G:[...Array(n)].map((_,i)=>D.createBindGroup({layout:(i?p1:p0).getBindGroupLayout(0),entries:[{binding:0,resource:i?v(i-1):vp.createView()},{binding:1,resource:v(i)}]}))};prec=null;for(const x of vues)x.g=null};
 o.reduit=(e,ts)=>{const c=e.beginComputePass(ts);for(let i=0;i<hz.n;i++){c.setPipeline(i?p1:p0);c.setBindGroup(0,hz.G[i]);c.dispatchWorkgroups(Math.ceil(Math.max(1,hz.W>>i)/8),Math.ceil(Math.max(1,hz.H>>i)/8))}c.end()};
 /** camera : vue à trier ; k : 0 image, 1 et 2 ombres ; dens : réglage des feuilles ; lots : feuilles à examiner */
 o.regle=(k,camera,oeil,dens,cacheOK)=>{const x=vues[k],a=x.a,u=new Uint32Array(a.buffer);pv.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);fr.setFromProjectionMatrix(pv);fr.planes.forEach((p,i)=>a.set([p.normal.x,p.normal.y,p.normal.z,p.constant],i*4));const oc=k===0&&cacheOK&&!!prec&&prec.o.distanceTo(oeil)<2.5;if(oc)a.set(prec.v,24);a.set([oeil.x,oeil.y,oeil.z,0],56);const P=(oc?prec.p:camera.projectionMatrix.elements);a.set([P[0],P[5],P[10],P[14]],60);u[64]=oc?1:0;u[65]=0;u[66]=k===0?1:0;u[67]=k===0?1:2;a.set([dens.x,dens.y,dens.z,dens.w],68);
  if(k===0&&cacheOK!==null)prec={v:Float32Array.from(camera.matrixWorldInverse.elements),p:Float32Array.from(camera.projectionMatrix.elements),o:oeil.clone()};x.oc=oc};
 /** second tri de l'image, contre la profondeur qu'elle vient d'écrire : ce qui se découvre en marchant n'a plus une image de retard */
 o.regle2=(camera,oeil)=>{const x=vues[3],a=x.a,P=camera.projectionMatrix.elements;a.set(vues[0].a);a.set(camera.matrixWorldInverse.elements,24);a.set([P[0],P[5],P[10],P[14]],60);new Uint32Array(a.buffer)[64]=1};
 const U3=[0,1,2,3].map(()=>['P','I','F'].map(()=>D.createBuffer({size:352,usage:B.UNIFORM|B.COPY_DST})));
 o.trie=(e,k,lots,ts={})=>{const x=vues[k],u=new Uint32Array(x.a.buffer),vh=k%3===0&&hz?hz.vue:vide;if(!x.g||x.vh!==vh){x.vh=vh;x.g=U3[k].map(b=>D.createBindGroup({layout:LV,entries:[{binding:0,resource:{buffer:b}},{binding:1,resource:vh}]}))}[o.nP,o.nI,0].forEach((n,i)=>{u[65]=n;D.queue.writeBuffer(U3[k][i],0,x.a)});
  const c=e.beginComputePass(ts),d=n=>{const w=Math.ceil(n/64);c.dispatchWorkgroups(Math.min(w,65535),Math.ceil(w/65535))};if(o.nP){c.setPipeline(pP);c.setBindGroup(0,x.g[0]);c.setBindGroup(1,gr(lP,o.pq,o.ix,o.vu,o.arP,o.soP));d(o.nP)}if(o.nI){c.setPipeline(pI);c.setBindGroup(0,x.g[1]);c.setBindGroup(1,gr(lI,o.li,o.ty,o.arI,o.smI,o.scI));d(o.nI)}if(lots){c.setPipeline(pF);c.setBindGroup(0,x.g[2]);c.setBindGroup(1,gr(lF,o.fe,o.los[k%3],o.arF,o.spF,o.sqF,o.reF));c.dispatchWorkgroups(lots)}c.end()};
 o.etat=()=>({hz:hz&&[hz.W,hz.H,hz.n],oc:vues[0].oc});return o}
/** découpe une liste d'indices en paquets, avec sphère et cône de chacun (repère du monde) */
export function paquets(ix,a,b,pos,mat,double){const N=384,L=[],p=new Float32Array(N*3),e=mat.elements;const{s,st,of,k}=pos;for(let i=a;i<b;i+=N){const n=Math.min(N,b-i);let x0=1e9,y0=1e9,z0=1e9,x1=-1e9,y1=-1e9,z1=-1e9;for(let j=0;j<n;j++){const q=(ix?ix[i+j]:i+j)*st+of,x=s[q]*k,y=s[q+1]*k,z=s[q+2]*k,X=e[0]*x+e[4]*y+e[8]*z+e[12],Y=e[1]*x+e[5]*y+e[9]*z+e[13],Z=e[2]*x+e[6]*y+e[10]*z+e[14];p[j*3]=X;p[j*3+1]=Y;p[j*3+2]=Z;if(X<x0)x0=X;if(X>x1)x1=X;if(Y<y0)y0=Y;if(Y>y1)y1=Y;if(Z<z0)z0=Z;if(Z>z1)z1=Z}
  const cx=(x0+x1)/2,cy=(y0+y1)/2,cz=(z0+z1)/2;let r=0;for(let j=0;j<n*3;j+=3)r=Math.max(r,(p[j]-cx)**2+(p[j+1]-cy)**2+(p[j+2]-cz)**2);let ax=0,ay=0,az=0,w=2;if(!double){const M=[];for(let j=0;j+8<n*3;j+=9){const ux=p[j+3]-p[j],uy=p[j+4]-p[j+1],uz=p[j+5]-p[j+2],vx=p[j+6]-p[j],vy=p[j+7]-p[j+1],vz=p[j+8]-p[j+2];let X=uy*vz-uz*vy,Y=uz*vx-ux*vz,Z=ux*vy-uy*vx;const l=Math.hypot(X,Y,Z);if(l<1e-9)continue;X/=l;Y/=l;Z/=l;ax+=X;ay+=Y;az+=Z;M.push(X,Y,Z)}const l=Math.hypot(ax,ay,az);if(l>1e-6){ax/=l;ay/=l;az/=l;let d=1;for(let j=0;j<M.length;j+=3)d=Math.min(d,M[j]*ax+M[j+1]*ay+M[j+2]*az);if(d>.1)w=Math.sqrt(1-d*d)}}
  L.push([cx,cy,cz,Math.sqrt(r),ax,ay,az,w,i-a,n])}return L}
