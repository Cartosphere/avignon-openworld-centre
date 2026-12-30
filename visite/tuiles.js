// Découpe une géométrie indexée en carrés : même mémoire de sommets, un morceau dessiné par carré visible
import * as T from 'three';
export function tuiles(g,L,ax=0,ay=2){const p=g.attributes.position,ix=g.index.array,n=ix.length/3,K=new Map(),qui=new Uint32Array(n);const X=i=>ax?p.getY(i):p.getX(i),Y=i=>ay===2?p.getZ(i):p.getY(i);
 for(let t=0;t<n;t++){const a=ix[t*3],b=ix[t*3+1],c=ix[t*3+2],k=(Math.floor((X(a)+X(b)+X(c))/3/L)+2048)*4096+Math.floor((Y(a)+Y(b)+Y(c))/3/L)+2048;let e=K.get(k);if(!e)K.set(k,e={i:K.size,n:0});e.n++;qui[t]=e.i}
 const C=[...K.values()];let o=0;for(const e of C){e.d=o;e.w=o;o+=e.n}const J=new ix.constructor(ix.length);for(let t=0;t<n;t++){const e=C[qui[t]],w=e.w++*3;J[w]=ix[t*3];J[w+1]=ix[t*3+1];J[w+2]=ix[t*3+2]}
 const I=new T.BufferAttribute(J,1),v=new T.Vector3();return C.map(e=>{const h=new T.BufferGeometry();for(const k in g.attributes)h.setAttribute(k,g.attributes[k]);h.setIndex(I);h.setDrawRange(e.d*3,e.n*3);const b=h.boundingBox=new T.Box3();for(let i=e.d*3;i<(e.d+e.n)*3;i++)b.expandByPoint(v.fromBufferAttribute(p,J[i]));h.boundingSphere=b.getBoundingSphere(new T.Sphere());return h})}
