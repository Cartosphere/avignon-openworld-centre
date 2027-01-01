// Lignes de voies et bandes cyclables (data/marquage.json, d'après OpenStreetMap). Chaque trait se pose sur la pente quand le sol est arrivé, par petites quantités à chaque image.
import * as T from 'three';
export async function marquage({d,M,sonde,cam,nuit}){
 const J=await fetch(d+'marquage.json').then(r=>r.ok?r.json():Promise.reject(new Error('marquage.json'))),G=new T.Group(),O=M(0,0,0),CEL=40,C=new Map(),cle=(x,z)=>Math.floor(x/CEL)+','+Math.floor(z/CEL);G.name='marquage';
 const g=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2),m=new T.MeshStandardMaterial({color:0xbdbab2,roughness:.9,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4});nuit(m,'tr');const I=new T.InstancedMesh(g,m,J.length);I.count=0;I.frustumCulled=false;I.receiveShadow=true;I.renderOrder=1;G.add(I);
 for(const[x,y,c,l,w]of J){const p=M(x/100,y/100,0),u=M(Math.cos(c/1000),Math.sin(c/1000),0).sub(O),t={x:p.x,z:p.z,dx:u.x,dz:u.z,l:l/200,w:w/200,n:0},k=cle(p.x,p.z);(C.get(k)??C.set(k,[]).get(k)).push(t)}
 const ray=new T.Ray(),sol=(x,z,y)=>{ray.origin.set(x,y,z);ray.direction.set(0,-1,0);return sonde(ray)?.point.y??null},m4=new T.Matrix4(),X=new T.Vector3(),Y=new T.Vector3(),Z=new T.Vector3(),P=new T.Vector3();
 /** 1 posé, 0 à reprendre plus tard, -1 abandonné */
 function pose(t){const y=cam.position.y+6,nx=-t.dz,nz=t.dx,S=(a,b,h)=>sol(t.x+t.dx*a+nx*b,t.z+t.dz*a+nz*b,h),o=S(0,0,y);if(o===null)return 0;
  // même niveau tout autour : ni pont au-dessus, ni trottoir, ni mur
  const q=[S(-t.l,0,o+1.2),S(t.l,0,o+1.2),S(0,-.5,o+1.2),S(0,.5,o+1.2),S(-6,0,o+2),S(6,0,o+2)];if(q.some(v=>v===null))return 0;if(Math.abs(q[0]-q[1])>t.l*.3||Math.abs((q[0]+q[1])/2-o)>.05||Math.abs(q[2]-o)>.05||Math.abs(q[3]-o)>.05||Math.abs(q[4]-o)>.9||Math.abs(q[5]-o)>.9)return-1;
  X.set(t.dx*2*t.l,q[1]-q[0],t.dz*2*t.l);Z.set(nx,q[3]-q[2],nz).multiplyScalar(2*t.w);Y.crossVectors(Z,X).normalize();P.set(t.x,Math.max(o,(q[0]+q[1])/2),t.z).addScaledVector(Y,.012);m4.makeBasis(X,Y,Z).setPosition(P);I.setMatrixAt(I.count++,m4);return 1}
 let F=[],att=0,tps=0;return{G,I,C,
  suit(dt){const c=cam.position;tps+=dt;if((att-=dt)<=0){att=.5;F=[];const i0=Math.floor(c.x/CEL),k0=Math.floor(c.z/CEL);for(let i=-3;i<=3;i++)for(let k=-3;k<=3;k++){const L=C.get(i0+i+','+(k0+k));if(L)for(const t of L)if(!t.ok&&t.n<=tps){const e=Math.hypot(t.x-c.x,t.z-c.z);if(e<115)F.push([e,t])}}F.sort((a,b)=>b[0]-a[0])}
   const n0=I.count;for(let n=0;n<8&&F.length;n++){const t=F.pop()[1];if(t.ok)continue;const r=pose(t);if(r)t.ok=r;else t.n=tps+1+Math.random()*2}if(I.count!==n0){I.instanceMatrix.clearUpdateRanges();I.instanceMatrix.addUpdateRange(n0*16,(I.count-n0)*16);I.instanceMatrix.needsUpdate=true}}}}
