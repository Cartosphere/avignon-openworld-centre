// Feuillage par cellules : hors champ ignoré, densité selon la distance. Les brins restants grandissent pour garder la masse de l'arbre.
import * as T from 'three';import {Q} from './qualite.js';
export const F={oeil:{value:new T.Vector3()},dens:{value:new T.Vector4(Q.feuille,Q.d0,Q.kmin,1)}};export const CELS=[];const CEL=48;
const dens=d=>F.dens.value.x*F.dens.value.w*Math.max(F.dens.value.z,Math.min(1,F.dens.value.y/Math.max(d,1)));
export const FEUILLE_V=`attribute vec4 iP;attribute vec4 iQ;attribute vec4 iC;uniform vec3 uOeil;uniform vec4 uDens;
vec3 rq(vec3 v){vec4 q=normalize(iQ);return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
float tailleF(){float k=uDens.x*uDens.w*max(uDens.z,min(1.,uDens.y/max(distance(iP.xyz,uOeil),1.)));return smoothstep(k*1.001,k*.86,iC.a)*pow(k,-.43);}
`;
/** P : [x,y,z,taille,_,_] ; coul(i,c) donne la couleur ; q(i,o) l'orientation */
export function grappes(P,coul,m,ombre){const G=new T.Group(),C=new Map(),o=new T.Object3D(),c=new T.Color(),pl=new T.PlaneGeometry(1,1);G.name='grappes';
 P.forEach((p,i)=>{const k=Math.floor(p[0]/CEL)+','+Math.floor(p[2]/CEL);C.has(k)?C.get(k).push(i):C.set(k,[i])});let s=77;const r=()=>(s=(s*16807)%2147483647)/2147483647;
 for(const l of C.values()){for(let i=l.length-1;i>0;i--){const j=r()*(i+1)|0,t=l[i];l[i]=l[j];l[j]=t}const n=l.length,a=new Float32Array(n*4),q=new Int8Array(n*4),k=new Uint8Array(n*4),b=new T.Box3(),v=new T.Vector3();
  l.forEach((i,j)=>{const p=P[i];a.set([p[0],p[1],p[2],p[3]],j*4);b.expandByPoint(v.set(p[0],p[1],p[2]));p.pose(o);o.quaternion.toArray(q_);for(let e=0;e<4;e++)q[j*4+e]=Math.round(q_[e]*127);coul(p,c);k[j*4]=Math.min(255,c.r*255+.5);k[j*4+1]=Math.min(255,c.g*255+.5);k[j*4+2]=Math.min(255,c.b*255+.5);k[j*4+3]=Math.floor(j/n*255)});b.expandByScalar(1.4);
  const g=new T.InstancedBufferGeometry();g.index=pl.index;for(const e of['position','normal','uv'])g.setAttribute(e,pl.attributes[e]);const at=(t,x,nz)=>{const y=new T.InstancedBufferAttribute(x,4,nz);y.onUpload(function(){if(globalThis.GARDE_GPU&&this.array.length>4)this.gpu=this.array;this.array=VIDE[x.constructor.name]});g.setAttribute(t,y)};at('iP',a,false);at('iQ',q,true);at('iC',k,true);
  g.instanceCount=n;g.boundingBox=b;g.boundingSphere=b.getBoundingSphere(new T.Sphere());const I=new T.Mesh(g,m);I.name='grappes';I.castShadow=I.receiveShadow=true;I.customDepthMaterial=ombre;I.matrixAutoUpdate=false;I.userData={n,b,occ:1};G.add(I);CELS.push(I)}return G}
const q_=[0,0,0,1],VIDE={Float32Array:new Float32Array(4),Int8Array:new Int8Array(4),Uint8Array:new Uint8Array(4)};
/** à chaque image : nombre de brins utiles par cellule */
export function regle(cam,haut){F.oeil.value.copy(cam.position);F.dens.value.w=haut?.6:1;for(const I of CELS){const d=I.userData.b.distanceToPoint(cam.position);I.geometry.instanceCount=Math.min(I.userData.n,Math.ceil(I.userData.n*dens(d)*1.01)+1)}}
