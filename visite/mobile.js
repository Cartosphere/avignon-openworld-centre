// commandes tactiles : manche à gauche, regard ailleurs, toucher du sol pour s'y rendre, feuilles qui montent du bas
import * as T from 'three';
const $=s=>document.querySelector(s),borne=(x,a,b)=>Math.min(b,Math.max(a,x));
export const TACTILE=matchMedia('(pointer:coarse)').matches||new URLSearchParams(location.search).has('tactile');
const RAYON=46,COURSE=1.55;
export function mobile({cv,cam,sc,pied,joy,K,etat,sonde,local,M,va,REP,photoSous,ouvre,selle,dit,sec}){
 const manche=$('#manche'),rc=new T.Raycaster(),bas=new T.Ray(new T.Vector3(),new T.Vector3(0,-1,0)),v=new T.Vector2();let J=null,R=null,but=null;
 // ---------- repère posé au sol, là où l'on va
 const an=new T.Mesh(new T.RingGeometry(.26,.36,40).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:.9,depthWrite:false,fog:false,polygonOffset:true,polygonOffsetFactor:-4,polygonOffsetUnits:-4}));an.visible=false;an.renderOrder=5;sc.add(an);
 const stop=()=>{but=null;an.visible=false};
 /** direction de marche vers le point touché, ou null */
 function cap(dt){if(!but)return null;if(joy.x||joy.y||K.KeyW||K.KeyS||K.KeyA||K.KeyD||K.ArrowUp||K.ArrowDown||Math.hypot(pied.x-but.x,pied.z-but.z)>4)return stop(),null;
  but.x=pied.x;but.z=pied.z;const dx=but.p.x-pied.x,dz=but.p.z-pied.z,d=Math.hypot(dx,dz);but.t+=dt;if(d<.4)return stop(),null;if(but.t>.6){if(but.d-d<.25)return stop(),null;but.t=0;but.d=d}
  const s=1+.12*Math.sin(performance.now()*.006);an.scale.set(s,1,s);return{x:dx/d,z:dz/d,v:d>12?5:borne(d*2.2,.9,2.8)}}
 function touche(x,y){
  if(etat.film)return;if(!etat.maq){const h=photoSous({clientX:x,clientY:y});if(h)return ouvre(h)}
  rc.near=0;rc.setFromCamera(v.set(x/innerWidth*2-1,1-y/innerHeight*2),cam);const h=sonde(rc.ray);
  if(etat.maq){let p=h?.point;if(!p){const k=-rc.ray.origin.y/rc.ray.direction.y;if(!(k>0&&k<6000))return;p=rc.ray.at(k,new T.Vector3())}
   const[a,b]=local(p);let m=null,dm=140;for(const l of[...REP.cles,...REP.P]){const d=Math.hypot(l.va[1]-a,l.va[2]-b)+(l.c==='boutique'?25:0);if(d<dm){dm=d;m=l}}
   if(m)return va(m.va);const f=cam.getWorldDirection(new T.Vector3()),q=local(p.clone().addScaledVector(f.setY(0).normalize(),20));return va(['Avignon',a,b,q[0],q[1],p.y+22])}
  if(!h||h.distance>70||selle())return;bas.origin.copy(h.point).addScaledVector(rc.ray.direction,-.45);bas.origin.y+=.35;const g=sonde(bas);if(!g||g.distance>6||!sec(g.point.y))return;
  but={p:g.point.clone(),d:1e9,t:.3,x:pied.x,z:pied.z};an.position.copy(but.p);an.position.y+=.04;an.visible=true;appris('sol')}
 // ---------- doigts
 const place=(x,y)=>{manche.style.setProperty('--x',x+'px');manche.style.setProperty('--y',y+'px')},lache=()=>{J=null;joy.x=joy.y=0;joy.court=false;manche.className='';manche.removeAttribute('style')};
 cv.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'||e.defaultPrevented)return;const d={id:e.pointerId,x:e.clientX,y:e.clientY,x0:e.clientX,y0:e.clientY,t:performance.now(),m:0};
  if(etat.maq){R=R?{...d,m:99}:d;return}
  if(!J&&e.clientX<innerWidth*.46&&e.clientY>innerHeight*.42){J=d;place(e.clientX,e.clientY)}else if(!R)R=d});
 addEventListener('pointermove',e=>{const d=J?.id===e.pointerId?J:R?.id===e.pointerId?R:null;if(!d)return;const dx=e.clientX-d.x0,dy=e.clientY-d.y0,r=Math.hypot(dx,dy);d.m=Math.max(d.m,r);
  if(d===J){if(d.m<7)return;const a=borne((r-6)/(RAYON-6),0,1);joy.x=dx/(r||1)*a;joy.y=-dy/(r||1)*a;joy.court=r>RAYON*COURSE;manche.className='tenu'+(joy.court?' court':'');const k=Math.min(1,RAYON/(r||1));manche.style.setProperty('--dx',dx*k+'px');manche.style.setProperty('--dy',dy*k+'px');if(r>25)appris('marche')}
  else if(!etat.maq){const s=1.9/Math.min(innerWidth,innerHeight*1.4);etat.lac+=(e.clientX-d.x)*s;etat.tan=borne(etat.tan+(e.clientY-d.y)*s,-1.45,1.45);if(d.m>30)appris('regard')}
  d.x=e.clientX;d.y=e.clientY});
 for(const n of['pointerup','pointercancel'])addEventListener(n,e=>{const d=J?.id===e.pointerId?J:R?.id===e.pointerId?R:null;if(!d)return;if(d===J)lache();else R=null;if(n==='pointerup'&&d.m<10&&performance.now()-d.t<320)touche(d.x0,d.y0)});
 addEventListener('blur',lache);cv.addEventListener('contextmenu',e=>e.preventDefault());
 // ---------- gestes expliqués une fois, effacés dès qu'ils sont faits
 const G=$('#gestes'),CLE='avignon-gestes';let reste=null,tG=0;
 function appris(k){if(!reste?.has(k))return;reste.delete(k);suivant()}
 /** un seul conseil à la fois ; sans geste au bout de 9 s, le suivant prend la place */
 function suivant(){clearTimeout(tG);const k=reste?.values().next().value;for(const e of G.children)e.classList.toggle('la',e.dataset.g===k);if(!k)return fini();tG=setTimeout(()=>{reste?.delete(k);suivant()},9000)}
 function fini(){reste=null;try{localStorage.setItem(CLE,'1')}catch{}setTimeout(()=>G.hidden=true,500)}
 function gestes(force){let vu=false;try{vu=!!localStorage.getItem(CLE)}catch{}if(vu&&!force)return;reste=new Set(['marche','regard','sol']);G.hidden=false;requestAnimationFrame(()=>suivant())}
 if(TACTILE){
  document.body.classList.add('tactile');$('#cote').append($('#b-auto')??'',$('#b-velo'));$('#barre').prepend($('#b-lieux'),$('#b-bal'));$('#p-lum .outils').append($('#b-cred'));
  // en-tête commun des feuilles : titre, poignée à tirer, bouton de fermeture
  for(const[id,t]of[['p-lieux','Où aller ?'],['p-bal',''],['p-lum','Réglages'],['p-cred','Sources']]){const p=$('#'+id),h=document.createElement('div'),b=document.createElement('button');h.className='tete';if(t){const s=document.createElement('strong');s.textContent=t;h.append(s)}else h.append(p.querySelector('h2'));b.type='button';b.className='clos';b.setAttribute('aria-label','Fermer');b.textContent='×';b.onclick=()=>p.hidePopover();h.append(b);p.prepend(h);
   let y0=null,t0=0;h.addEventListener('pointerdown',e=>{if(e.target===b)return;y0=e.clientY;t0=performance.now();h.setPointerCapture(e.pointerId);p.style.transition='none'});h.addEventListener('pointermove',e=>{if(y0!==null)p.style.transform=`translateY(${Math.max(0,e.clientY-y0)}px)`});
   for(const n of['pointerup','pointercancel'])h.addEventListener(n,e=>{if(y0===null)return;const d=e.clientY-y0,vif=d/(performance.now()-t0);y0=null;p.style.transition='';p.style.transform='';if(n==='pointerup'&&(d>90||d>25&&vif>.5))p.hidePopover()})}
  const pe=$('#b-plein');if(document.fullscreenEnabled){pe.hidden=false;pe.onclick=()=>{$('#p-lum').hidePopover();document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen({navigationUI:'hide'}).catch(()=>{})};document.addEventListener('fullscreenchange',()=>pe.textContent=document.fullscreenElement?'Quitter le plein écran':'Plein écran')}
  const bg=$('#b-gestes');bg.hidden=false;bg.onclick=()=>{$('#p-lum').hidePopover();gestes(true)};
  // le clavier ne recouvre pas la feuille ouverte
  const vv=window.visualViewport,kb=()=>document.documentElement.style.setProperty('--clavier',Math.max(0,innerHeight-vv.height-vv.offsetTop)+'px');vv?.addEventListener('resize',kb);vv?.addEventListener('scroll',kb);
  new MutationObserver(()=>{if(document.body.classList.contains('maquette')){lache();stop();dit?.('Touchez un endroit pour y descendre.',6)}}).observe(document.body,{attributeFilter:['class']});
 }
 return{cap,stop,gestes,touche,get but(){return but}}}
