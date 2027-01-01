import {Q} from './qualite.js';
// Enseignes et plaques de rue : quads avec lettres en champ de distance (nettes de près, sans image de logo)
import * as T from 'three';
export async function enseignes(d,o,{M,nuit,U}){
 const [b,tx]=await Promise.all([fetch(d+'enseignes.bin').then(r=>r.arrayBuffer()),new T.TextureLoader().loadAsync(d+(Q.tex<1?'enseignes_l.png':'enseignes.png'))]);
 tx.flipY=false;tx.colorSpace=T.NoColorSpace;tx.format=T.RedFormat;tx.unpackAlignment=1;/* image en gris : un octet par point au lieu de quatre */tx.generateMipmaps=true;tx.minFilter=T.LinearMipmapLinearFilter;tx.anisotropy=8;tx.needsUpdate=true;
 const D=new Float32Array(b),S=20,n=D.length/S,g=new T.BufferGeometry(),A={position:3,normal:3,uv:2,aCel:4,aFond:3,aLet:3,aOpt:2},B={},O=M(0,0,0);
 for(const k in A)B[k]=new Float32Array(n*A[k]);let q=0;
 for(let i=0;i<n;i++){const e=i*S,p=M(D[e]+o[0],D[e+1]+o[1],D[e+2]),v=M(D[e+3],D[e+4],0).sub(O);p.toArray(B.position,i*3);B.normal.set([v.x,D[e+5],v.z],i*3);let j=e+6;for(const k of['uv','aCel','aFond','aLet','aOpt']){B[k].set(D.subarray(j,j+A[k]),i*A[k]);j+=A[k]}}
 for(const k in A)g.setAttribute(k,new T.BufferAttribute(B[k],A[k]));
 const I=new Uint32Array(n/4*6);for(let i=0;i<n;i+=4)I.set([i,i+1,i+2,i,i+2,i+3],q),q+=6;g.setIndex(new T.BufferAttribute(I,1));
 const m=new T.MeshStandardMaterial({roughness:.55,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4,side:T.DoubleSide});
 m.onBeforeCompile=s=>{s.uniforms.tE={value:tx};
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute vec4 aCel;attribute vec3 aFond,aLet;attribute vec2 aOpt;varying vec2 vE;varying vec4 vCel;varying vec3 vFo,vLe;varying vec2 vOp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvE=uv;vCel=aCel;vFo=aFond;vLe=aLet;vOp=aOpt;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform sampler2D tE;varying vec2 vE;varying vec4 vCel;varying vec3 vFo,vLe;varying vec2 vOp;float lettre=0.;')
  .replace('#include <color_fragment>',`vec2 cu=mix(vCel.xy,vCel.zw,vE),gx=dFdx(cu),gy=dFdy(cu);if(vE.x>0.&&vE.y>0.&&vE.x<1.&&vE.y<1.){float t=textureGrad(tE,cu,gx,gy).r;vec2 px=vec2(textureSize(tE,0));float f=max(length(gx*px),length(gy*px));float w=clamp(f*.5/6.*.75,.01,.5);lettre=smoothstep(.5-w,.5+w,t);}
   if(vOp.x<.5&&lettre<.5)discard;diffuseColor.rgb=mix(vFo,vLe,lettre);`)
  .replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=vOp.y*uNuit*(vE.x<-5.?vFo*(vOp.y>.99?5.:0.):mix(vFo*.35,vLe*1.5,lettre));')};
 nuit(m,'ens');const x=new T.Mesh(g,m);x.receiveShadow=true;x.name='enseignes';x.matrixAutoUpdate=false;return x}
