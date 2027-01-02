// Lampadaires des rues et boulevards : mâts posés par règle (code/src/lampes_voies.py), regroupés en peu d'appels d'affichage autour du visiteur.
import * as T from 'three';import {Piece} from './mobilier.js';
const GR=[.085,.10,.095],VERRE=[1,.90,.66];
/** mât conique, crosse vers la chaussée (+x) et tête plate ; h : hauteur, l : portée */
function mat(h,l){const p=new Piece(),b=h>7?.095:.07,n=8;p.tour([[b*1.55,0],[b*1.55,.05],[b*1.15,.08],[b*1.1,.9],[b,.95],[b*.52,h-.35]],n,GR);
 p.tube([[0,h-.4,0],[.05,h-.12,0],[l*.25,h+.06,0],[l-.3,h+.14,0]],[b*.5,b*.46,b*.4,b*.34],5,GR);
 const y=h+.13;p.caisse([[y-.045,.66,.25,l],[y,.72,.30,l],[y+.05,.60,.22,l-.03]],.06,GR);p.boite(l+.04,y-.05,0,.44,.014,.17,VERRE);return p.fin()}
/** rend {G, maj(cam), L : lumières [x, y, z, force]} */
export async function lampes({d,nuit,leger}){
 const J=await fetch(d+'lampes.json').then(r=>r.ok?r.json():Promise.reject(new Error('lampes.json'))),TY=[[8.2,1.7,1.5],[5.6,1.,1.1]],G=new T.Group(),P=[],L=[];
 for(let i=0;i<J.length;i+=5){const[x,y,z,a,k]=[J[i]/10,J[i+1]/100,J[i+2]/10,J[i+3]/100,J[i+4]];P.push({x,y,z,a,k});const l=TY[k][1]+.5;L.push([x+Math.cos(a)*l,y,z-Math.sin(a)*l,TY[k][2],x+Math.cos(a)*(l-.5),y+TY[k][0]+.06,z-Math.sin(a)*(l-.5)])}
 const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.55,metalness:.2,flatShading:true,side:T.DoubleSide});nuit(m,'mat','if(vColor.r>.85&&vColor.b<.80&&vColor.b>.25&&vColor.g>.6)outgoingLight+=vec3(7.,4.6,2.3)*uNuit;');
 const I=TY.map(([h,l],k)=>{const o=new T.InstancedMesh(mat(h,l),m,Math.max(1,P.filter(p=>p.k===k).length));o.name='mats';o.frustumCulled=false;o.castShadow=!leger;o.receiveShadow=true;o.count=0;G.add(o);return o});
 const q=new T.Object3D();let ox=1e9,oz=1e9,pres=[];
 return{G,L,P,maj(c,pied){/* le visiteur contourne le mât */if(pied)for(const p of pres){const dx=pied.x-p.x,dz=pied.z-p.z,d=Math.hypot(dx,dz);if(d<.38&&d>.01&&Math.abs(pied.y-p.y)<2){pied.x+=dx/d*(.38-d);pied.z+=dz/d*(.38-d)}}
  if(Math.hypot(c.x-ox,c.z-oz)<12)return;ox=c.x;oz=c.z;const R=c.y>60?1e9:leger?240:520,n=[0,0];pres=P.filter(p=>(p.x-ox)**2+(p.z-oz)**2<900);for(const p of P){if((p.x-ox)**2+(p.z-oz)**2>R*R)continue;q.position.set(p.x,p.y,p.z);q.rotation.y=p.a;q.updateMatrix();I[p.k].setMatrixAt(n[p.k]++,q.matrix)}I.forEach((o,k)=>{o.count=n[k];o.instanceMatrix.needsUpdate=true})}}}
