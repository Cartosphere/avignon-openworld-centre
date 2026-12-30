// Les quatre roues à aubes de la rue des Teinturiers : construites et animées seulement quand on approche
import * as T from 'three';
const N=16;
function roue(r,l,bois,fer){const P=[],C=[],I=[];
 const poutre=(a,b,e,f,c)=>{const d=b.clone().sub(a).normalize(),u=Math.abs(d.x)>.9?new T.Vector3(0,1,0):new T.Vector3(1,0,0),v=d.clone().cross(u).normalize(),w=v.clone().cross(d).normalize(),o=P.length/3;for(const q of[a,b])for(const[s,t]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const p=q.clone().addScaledVector(w,s*e).addScaledVector(v,t*f);P.push(p.x,p.y,p.z);const k=.82+.3*Math.abs(Math.sin(p.x*7.1+p.y*3.7+p.z*5.3));C.push(c[0]*k,c[1]*k,c[2]*k)}
  for(const[i,j,k,m]of[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[3,2,1,0],[4,5,6,7]])I.push(o+i,o+j,o+k,o+i,o+k,o+m)};
 const p=(x,a,q)=>new T.Vector3(x,q*Math.sin(a),q*Math.cos(a)),h=l/2;poutre(new T.Vector3(-h-.42,0,0),new T.Vector3(h+.42,0,0),.085,.085,fer);
 for(const x of[-h,h]){for(let k=0;k<8;k++){const a=k*Math.PI/4;poutre(p(x,a,.08),p(x,a,r*.98),.04,.055,bois)}
  for(let k=0;k<N;k++){const a=k*2*Math.PI/N,b=(k+1)*2*Math.PI/N;poutre(p(x,a,r*.80),p(x,b,r*.80),.04,.085,bois);poutre(p(x,a,r*.42),p(x,b,r*.42),.028,.05,bois)}
  for(let k=0;k<8;k++){const a=k*Math.PI/4+Math.PI/8;poutre(p(x,a-.36,r*.44),p(x,a+.36,r*.78),.022,.035,bois)}}
 if(l>2.6)for(let k=0;k<8;k++){const a=k*Math.PI/4;poutre(p(0,a,.08),p(0,a,r*.9),.035,.045,bois)}
 for(let k=0;k<N;k++){const a=k*2*Math.PI/N;for(const q of[.90,.985]){const c=p(0,a,r*q),A=c.clone(),B=c.clone();A.x=-h-.05;B.x=h+.05;const d=new T.Vector3(0,Math.sin(a),Math.cos(a)),n=new T.Vector3(0,Math.cos(a),-Math.sin(a)),o=P.length/3;for(const x of[A,B])for(const[s,t]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const v=x.clone().addScaledVector(d,s*r*.042).addScaledVector(n,t*.018);P.push(v.x,v.y,v.z);const g=.75+.35*Math.abs(Math.sin(k*3.3+q*50+v.x*2.));C.push(bois[0]*g,bois[1]*g*(q>.95?1.08:1),bois[2]*g)}for(const[i,j,m,w]of[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[3,2,1,0],[4,5,6,7]])I.push(o+i,o+j,o+m,o+i,o+m,o+w)}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(C,3));g.setIndex(I);return g}
/** L : [x,y,z axe, cap x, cap y, rayon, largeur] dans le repère du centre */
export async function roues(url,{M,nuit,jouet}){const L=await fetch(url).then(r=>r.json()),G=new T.Group(),W=[];G.name='roues';const O=M(0,0,0);
 const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.88,flatShading:true});nuit(m,'i');
 L.forEach(([x,y,z,u,v,r,l],i)=>{const vieux=i===0,o=new T.Mesh(roue(r,l,vieux?[.30,.275,.24]:[.115,.085,.06],[.05,.048,.046]),m),c=M(x,y,z),d=M(u,v,0).sub(O).normalize(),s=new T.Group();s.position.copy(c);s.rotation.y=Math.atan2(d.x,d.z);s.add(o);o.castShadow=o.receiveShadow=true;o.rotation.x=i*.7;s.visible=false;G.add(s);W.push({s,o,c,w:(.30+.05*(i%3))})});
 let t=0;return{G,W,suit(dt,cam){t-=dt;if(t<0){t=.4;for(const w of W)w.s.visible=w.c.distanceTo(cam.position)<160}for(const w of W)if(w.s.visible)w.o.rotation.x-=dt*w.w}}}
