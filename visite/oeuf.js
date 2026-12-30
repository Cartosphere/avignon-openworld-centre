// Clin d'œil : le repère de Cartosphere, à la porte arrière de la Villa Créative. On le touche, la ville devient une carte.
import * as T from 'three';
export const CARTE_U={uCb:{value:new T.Vector4(0,0,0,0)}};
/** à placer après la couleur : papier crème, courbes de niveau et front d'onde ; fin = pas en mètres */
export const CARTE=pas=>`if(uCb.w>0.){float cd=distance(vWP.xz,uCb.xy),ci=(1.-smoothstep(uCb.z-1.5,uCb.z,cd))*uCb.w;if(ci>0.){float ch=vWP.y/${pas},cf=fwidth(ch)+1e-4,cl=1.-smoothstep(.6,1.6,abs(fract(ch-.5)-.5)/cf),cm=1.-smoothstep(1.2,2.4,abs(fract(ch/5.-.5)-.5)*5./cf);cl*=1.-smoothstep(.3,.7,cf);vec3 cp=mix(vec3(.80,.73,.58),vec3(.93,.90,.82),clamp(dot(diffuseColor.rgb,vec3(.4)),0.,1.));cp=mix(cp,vec3(.42,.17,.05),max(cl*.62,cm*.9*(1.-smoothstep(.3,.7,cf))));diffuseColor.rgb=mix(diffuseColor.rgb,cp,ci);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.92,.12,.03),smoothstep(2.4,0.,abs(cd-uCb.z+1.))*uCb.w);}}`;
export async function oeuf({P,N,nuit,dit}){const J=await fetch('data/oeuf.json').then(r=>r.json()),tx=await new T.TextureLoader().loadAsync('data/oeuf.png');tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;
 const G=new T.Group(),R=.27,s=new T.Shape(),q=J.repere;G.name='oeuf';G.position.copy(P);G.rotation.y=Math.atan2(N.x,N.z);for(let i=0;i<q.length;i+=2)s[i?'lineTo':'moveTo'](q[i]*R,q[i+1]*R);
 const M=(c,r=.45,e=0)=>{const m=new T.MeshStandardMaterial({color:c,roughness:r,emissive:c,emissiveIntensity:e});nuit(m,'i');return m},add=(g,m,p)=>{const o=new T.Mesh(g,m);o.castShadow=o.receiveShadow=true;(p??G).add(o);return o};
 // socle et plaque
 const so=M(0x18323c,.6),pl=new T.MeshStandardMaterial({map:tx,roughness:.5});nuit(pl,'i');const a=add(new T.BoxGeometry(.52,.70,.30),so);a.position.y=.33;const b=add(new T.BoxGeometry(.58,.05,.36),so);b.position.y=.70;const c=add(new T.PlaneGeometry(.50,.25),pl);c.position.set(0,.47,.152);
 const v=new T.Group();v.position.y=1.32;G.add(v);const og=M(0xe94f2d,.38,.10),g=new T.ExtrudeGeometry(s,{depth:.07,bevelEnabled:true,bevelSize:.010,bevelThickness:.012,bevelSegments:2,curveSegments:1});g.translate(0,0,-.035);add(g,og,v);
 const t=new T.Group();v.add(t);add(new T.SphereGeometry(R*.50,28,18),M(0x1c3e4a,.35,.08),t);const li=M(0xf3ede0,.5,.25),r=R*.503;for(let k=0;k<4;k++){const o=add(new T.TorusGeometry(r,.0042,6,48),li,t);o.rotation.y=k*Math.PI/4}for(const y of[-.55,0,.55]){const o=add(new T.TorusGeometry(r*Math.sqrt(1-y*y),.0042,6,48),li,t);o.rotation.x=Math.PI/2;o.position.y=r*y}
 G.visible=false;const C=P.clone().add(new T.Vector3(0,1.2,0)),X=new T.Raycaster(),u=CARTE_U.uCb.value;let e=0,vu=false,on=0,tour=0,fin=0;const $=k=>document.querySelector(k);
 const fiche=(n,ti,p,d)=>{$('#t-n').textContent=n;$('#t-t').textContent=ti;$('#t-p').textContent=p;$('#trouve').classList.add('la');clearTimeout(fin);fin=setTimeout(()=>$('#trouve').classList.remove('la'),d)};
 const O={G,get actif(){return on>0},
  /** vrai si le regard ou le doigt vise le repère, à moins de 7 m */
  vise(p,cam){if(!G.visible||cam.position.distanceTo(C)>7)return false;X.setFromCamera(p,cam);return X.ray.distanceSqToPoint(C)<.16},
  lance(){if(on>0)return;on=22;dispatchEvent(new Event('cartosphere:clin'));tour=1;u.set(P.x,P.z,0,1);fiche('Cartosphere','La ville devient une carte','Courbes tous les 25 cm au sol, tous les mètres sur les murs. Tout revient dans un instant.',9000)},
  suit(dt,cam){const d=cam.position.distanceTo(C);G.visible=d<90;if(G.visible){e+=dt;tour=Math.max(0,tour-dt*.45);const k=1-Math.min(1,Math.max(0,(d-3)/5));v.position.y=1.32+.03*Math.sin(e*1.7)+.05*k;t.rotation.y+=dt*(.5+k*1.2+tour*9);v.rotation.y=Math.sin(e*.6)*.28*(1-k)+tour*tour*12.566;
    if(d<3.6&&!vu){vu=true;fiche('Bien trouvé','Cartosphere est ici','Vous êtes à l’arrière de la Villa Créative. Touchez le repère, ou appuyez sur Entrée.',9000)}if(d>14)vu=false}
   if(on>0){on-=dt;const w=22-on;u.z=2+w*w*2.2+w*6;u.w=Math.min(1,on/2.5);if(on<=0)u.w=0}}};
 return O}
