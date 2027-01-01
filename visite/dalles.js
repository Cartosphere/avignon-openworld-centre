// La ville arrive par dalles d'environ 100 m : les plus proches d'abord, les autres au fil du chemin
import * as T from 'three';import {Q} from './qualite.js';
const TY={i1:Int8Array,u1:Uint8Array,i2:Int16Array,i4:Int32Array};
function plan(u,o0,[t,c,n,o]){const A=TY[t],w=A.BYTES_PER_ELEMENT,N=n*c,r=new Uint8Array(N*w);for(let j=0;j<w;j++)for(let i=0,p=o0+o+j*N;i<N;i++)r[i*w+j]=u[p+i];const a=new A(r.buffer),f=new A(N);for(let e=0;e<c;e++){let s=0;for(let i=0;i<n;i++){s=(s+a[e*n+i]);f[i*c+e]=s;s=f[i*c+e]}}return f}
export function decode(b){const u=new Uint8Array(b),L=new DataView(b).getUint32(0,true),J=JSON.parse(new TextDecoder().decode(u.subarray(4,4+L))),o=4+L;return J.map(d=>{const g=new T.BufferGeometry(),q=new Uint16Array(plan(u,o,d.P).buffer),n=q.length/3,p=new Float32Array(n*3),B=d.b;for(let i=0;i<n;i++)for(let e=0;e<3;e++)p[i*3+e]=B[e]+q[i*3+e]/65535*B[3+e];g.setAttribute('position',new T.BufferAttribute(p,3));
 if(d.U){const a=plan(u,o,d.U),v=new Float32Array(a.length);for(let i=0;i<a.length;i++)v[i]=a[i]/16384;g.setAttribute('uv',new T.BufferAttribute(v,2))}if(d.N)g.setAttribute('normal',new T.BufferAttribute(plan(u,o,d.N),3,true));if(d.C)g.setAttribute('color',new T.BufferAttribute(plan(u,o,d.C),d.C[1],true));
 const x=plan(u,o,d.I);g.setIndex(new T.BufferAttribute(n<65536?new Uint16Array(x):new Uint32Array(x.buffer),1));g.boundingBox=new T.Box3(new T.Vector3(...B.slice(0,3)),new T.Vector3(B[0]+B[3],B[1]+B[4],B[2]+B[5]));g.boundingSphere=g.boundingBox.getBoundingSphere(new T.Sphere());return{m:d.m,g}})}
const VIDE={};/** libère la copie en mémoire vive une fois la géométrie sur la carte graphique */
export function allege(g){for(const a of[...Object.values(g.attributes),g.index])a?.onUpload(function(){if(globalThis.GARDE_GPU&&this.array.length>4)this.gpu=this.array;const C=this.array.constructor;this.array=VIDE[C.name]??=new C(4)})}
export class Dalles{
 constructor(L,poser,oter){this.L=L.map(d=>({...d,e:0}));this.poser=poser;this.oter=oter;this.n=0;this.t=0;this.octets=0;this.max=Q.nom==='leger'?2:4}
 a(x,y){return this.L.find(d=>Math.abs(x-d.x)<=d.t/2&&Math.abs(y-d.y)<=d.t/2)}
 ok(x,y){const d=this.a(x,y);return!!d&&d.e===2}
 dist(d,x,y){return Math.hypot(Math.max(0,Math.abs(x-d.x)-d.t/2),Math.max(0,Math.abs(y-d.y)-d.t/2))}
 charge(d){if(d.e)return d.pr;d.e=1;this.n++;return d.pr=(async()=>{try{const r=await fetch('data/dalles/'+d.n+'.bin?'+d.o);if(!r.ok)throw Error(d.n+' '+r.status);const b=await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();this.octets+=d.o;await this.poser(d,decode(b));d.e=2;d.rate=0}catch(e){d.e=0;d.rate=(d.rate||0)+1;d.apres=performance.now()+2000*d.rate;console.info('dalle',e.message)}finally{this.n--}})()}
 /** tout ce qu'il faut pour marcher ici, gardé en mémoire jusqu'à l'arrivée ; suivi(fait,total) en octets */
 async pret(x,y,R,suivi){this.vise={x,y,R};const A=this.L.filter(d=>this.dist(d,x,y)<=Math.min(R,d.r??R)).sort((a,b)=>this.dist(a,x,y)-this.dist(b,x,y)),tot=A.reduce((s,d)=>s+d.o,0);let f=0,i=0;const file=async()=>{while(i<A.length){const d=A[i++];for(let k=0;k<4&&d.e!==2;k++){await this.charge(d);if(d.e!==2)await new Promise(r=>setTimeout(r,800))}f+=d.o;suivi?.(f,tot)}};await Promise.all([file(),file(),file(),file()])}
 /** à chaque image, bon marché : demande la suite, rend la mémoire de ce qui est loin */
 suit(t,x,y,dx,dy,R,garde){if(t<this.t)return;this.t=t+350;let m=null,mv=1e9;for(const d of this.L){const q=this.dist(d,x,y);if(d.e===2&&q>(d.r?d.r*1.4:garde)&&!(this.vise&&this.dist(d,this.vise.x,this.vise.y)<=this.vise.R)){this.oter(d);d.e=0;continue}if(d.e||q>Math.min(R,d.r??R)||t<(d.apres||0))continue;const v=q-((d.x-x)*dx+(d.y-y)*dy)*.35;if(v<mv){mv=v;m=d}}if(m&&this.n<this.max){this.charge(m);this.t=t+60}}
}
