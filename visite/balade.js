// Balade à vélo : conduite, parcours guidé, points d'histoire, chasse aux détails et carnet.
import * as T from 'three';
import {velo} from './velo.js';
const $=s=>document.querySelector(s),lim=T.MathUtils.clamp,douce=matchMedia('(prefers-reduced-motion:reduce)');
const ETAPES=[
 {v:[36,-84,46],n:'Palais des Papes',t:"Benoît XII ouvre le grand chantier en 1335, Clément VI l'agrandit : moins de vingt ans suffisent pour élever cette forteresse. Au nord, le Palais vieux, austère. Au sud, le Palais neuf, confié à l'architecte Jean de Louvres. Six conclaves se sont tenus ici.",i:'Deux tourelles pointues encadrent l’entrée. En face, l’Hôtel des Monnaies cache une autre trouvaille.'},
 {v:[-58,-240,40],n:"Place de l'Horloge",t:"En 1447, la ville achète une ancienne demeure de cardinal pour y loger ses consuls. Sa tour devient beffroi et reçoit une horloge vers 1471 : la place lui doit son nom. L'hôtel de ville actuel (1845-1856) l'enveloppe. À côté, le théâtre brûle en 1846 et il est reconstruit aussitôt par Charpentier et Feuchère.",i:'Trois détails se cachent autour de la place.'},
 {v:[117,-243.4,28],n:'Basilique Saint-Pierre',t:"La façade, en gothique flamboyant, date de 1512-1524. Les deux portes de noyer, hautes de quatre mètres, ont été sculptées en 1551 par Antoine Volard, menuisier venu du Dauphiné.",i:'Regardez ce qui sépare les deux portes.'},
 {n:'Rue de la Banasterie',t:"Banasto, en provençal, c'est le panier d'osier. Les banastiers, les vanniers, tenaient boutique au bout de cette rue, près du Rhône. Celui qui est accroché à votre guidon est là pour eux.",i:'Demi-tour : la suite repasse derrière le palais, par la rue Peyrolerie.'},
 {v:[0,118,40],n:'Petit Palais',t:"Ancienne demeure de cardinal, puis palais des archevêques. À la fin du XVe siècle, Julien de la Rovère, futur pape Jules II, fait refaire ses façades sud et ouest. C'est un musée depuis 1976, avec plus de trois cents peintures de primitifs italiens.",i:'Au-dessus du palais, une Vierge dorée brille déjà.'},
 {v:[72,11,66],n:'Notre-Dame des Doms',t:"La cathédrale romane remonte au milieu du XIIe siècle. La Vierge qui domine le clocher a été posée en 1859 : 4,5 tonnes de plomb doré, redorées pour l'an 2000.",i:'Le jardin est interdit aux vélos : laissez le vôtre ici et continuez à pied.',pied:true},
 {v:[96.8,124.5,56],n:'Bassin du jardin des Doms',t:"Le rocher, habité dès la préhistoire, est devenu un jardin au XIXe siècle. Autour de vous, rien n'est modelé : arbres et allées viennent d'un relevé 3D du vrai jardin.",i:'Une statue de bronze se dresse au milieu de l’eau.',pied:true},
 {v:[-118,247,26],n:'Belvédère sur le Rhône',t:"Le pont Saint-Bénézet est construit entre 1177 et 1185. Il comptait vingt-deux arches ; abandonné au XVIIe siècle après des ruines répétées, il n'en garde que quatre.",i:'Deux derniers détails se cherchent d’ici, l’un tout près, l’autre très loin.',pied:true}];
// d : portée en mètres ; r : rayon apparent de l'objet
const DETAILS=[
 {k:'tourelles',n:'Les tourelles de la porte des Champeaux',c:'Deux aiguilles de pierre au-dessus de l’entrée du palais.',f:'Elles reposent sur des culs-de-lampe, comme suspendues au mur.',p:[[0,0,0]],d:120,r:4},
 {k:'cadran',n:"Le cadran de l'hôtel de ville",c:'Il donne l’heure sous un fronton, place de l’Horloge.',f:"C'est l'horloge du XIXe siècle ; la première, vers 1471, était dans la tour derrière.",p:[[-57.6,-243.2,44.7]],d:75,r:1.4},
 {k:'moliere',n:'Molière et Corneille',c:'Deux auteurs assis montent la garde devant un théâtre.',f:'Les deux statues de la façade sont attribuées aux frères Brian.',p:[[-55.4,-190.1,29],[-55.4,-200.6,29]],d:48,r:1.4},
 {k:'beffroi',n:'Le beffroi du Jacquemart',c:'Une tour gothique dépasse des toits, derrière la mairie.',f:'Deux automates, Jacquemart et sa femme Jacote, y sonnaient les heures.',p:[[-92,-241,66]],d:170,r:5},
 {k:'trumeau',n:"La Vierge à l'Enfant de Saint-Pierre",c:'Elle se tient debout entre deux portes de noyer.',f:'Le pilier qui la porte s’appelle un trumeau.',p:[[116.4,-243.4,25.4]],d:26,r:.9},
 {k:'borghese',n:'Les aigles et les dragons des Borghèse',c:'Des bêtes de pierre perchées en face du palais.',f:'Emblèmes de Scipion Borghèse, légat du pape Paul V, sur la façade de l’Hôtel des Monnaies, datée de 1619.',p:[[0,0,0]],d:75,r:2.4},
 {k:'doree',n:'La Vierge dorée',c:'Elle brille plus haut que tout le reste.',f:'4,5 tonnes de plomb doré, posées sur le clocher en 1859.',p:[[72,11.2,95]],d:170,r:3},
 {k:'venus',n:'La Vénus aux hirondelles',c:'Du bronze au milieu de l’eau.',f:'Une œuvre de Félix Charpentier, présentée au Salon de Paris en 1894.',p:[[0,0,0]],d:38,r:1.5},
 {k:'nicolas',n:'La chapelle Saint-Nicolas',c:'Une petite église posée sur une pile de pont.',f:'Saint Nicolas est le patron des bateliers.',p:[[-118.3,247.1,28]],d:330,r:5},
 {k:'ventoux',n:'Le mont Ventoux',c:'Il ferme l’horizon, au nord-est.',f:'Il culmine à 1 910 mètres, à une quarantaine de kilomètres d’ici.',p:[[37187,25682,1700]],d:6e4,r:1500,loin:true}];
export async function balade(X){
 const{sc,cam,M,K,joy,cap,pied,sonde,pousse,dans,bon,va,etat,cv}=X,B=velo();sc.add(B.G);B.G.visible=false;
 const{legs,det}=await fetch('data/balade.json').then(r=>r.json());for(const d of DETAILS){if(det?.[d.k])d.p=det[d.k];d.q=d.p.map(p=>M(...p))}
 const P=[],fins=[0];for(const l of legs){for(const p of(P.length?l.slice(1):l))P.push(new T.Vector3(...p));fins.push(P.length-1)}
 const cum=[0];for(let i=1;i<P.length;i++)cum.push(cum[i-1]+Math.hypot(P[i].x-P[i-1].x,P[i].z-P[i-1].z));
 // --- carnet conservé d'une visite à l'autre
 const CLE='avignon-balade';let S={e:0,t:[]};try{const s=JSON.parse(localStorage.getItem(CLE));if(s&&Number.isInteger(s.e)&&s.e>=0&&s.e<=8&&Array.isArray(s.t))S={e:s.e,t:s.t.filter(k=>DETAILS.some(d=>d.k===k))}}catch{}
 const garde=()=>{try{localStorage.setItem(CLE,JSON.stringify(S))}catch{}};
 let selle=false,by=0,s=0,dl=0,pen=0,rou=0,vy=0,sol=true,yc=0,off=0,lacP=0,calme=9,actif=false,ip=0,tDit=0,ts=0,arrete=0,tFa=0;
 const f=new T.Vector3(),o=new T.Vector3(),w=new T.Vector3(),ray=new T.Ray();
 const dit=(h,d=5)=>{const e=$('#dit');e.textContent=h;e.classList.add('la');clearTimeout(tDit);tDit=setTimeout(()=>e.classList.remove('la'),d*1000)};
 const sous=(x,y,z)=>{ray.origin.set(x,y,z);ray.direction.set(0,-1,0);return sonde(ray)?.point.y??null};
 // le jardin (grilles OpenStreetMap « bicycle=no ») et le tablier du pont
 const interdit=p=>{const l=X.local(p);return l[0]>30&&l[0]<190&&l[1]>18&&l[1]<246&&p.y>17||l[0]<-68&&l[1]>172&&p.y>3.5||hall(l)};const hall=([x,y])=>{const a=x-920.5,b=y+154.3,s=a*.96+b*.281,e=b*.96-a*.281;return Math.abs(s)<13.5&&e>-.8&&e<27.5};
 // --- sonnette
 let son=null;function sonne(){if($('#c-son')?.checked===false){ts=.45;return}try{son??=new AudioContext();const t=son.currentTime;for(let k=0;k<2;k++)for(const[h,a,d]of[[2093,.16,1.1],[4310,.07,.7],[6420,.035,.4]]){const u=son.createOscillator(),g=son.createGain();u.frequency.value=h;g.gain.setValueAtTime(0,t+k*.17);g.gain.linearRampToValueAtTime(a,t+k*.17+.004);g.gain.exponentialRampToValueAtTime(.0004,t+k*.17+d);u.connect(g).connect(son.destination);u.start(t+k*.17);u.stop(t+k*.17+d+.05)}}catch{}ts=.45}
 // --- monter, descendre
 const bouton=()=>{$('#b-velo').setAttribute('aria-pressed',selle);$('#b-pied').setAttribute('aria-pressed',!selle&&!etat.maq);document.body.classList.toggle('selle',selle)};
 function monte(){if(selle)return true;if(etat.maq)X.mode(false);if(interdit(pied)){dit('Ici on marche : vélo interdit.');return false}selle=true;etat.vol=false;by=etat.lac;s=dl=pen=rou=off=0;vy=0;yc=pied.y;etat.tan=-.12;lacP=etat.lac;B.G.visible=true;bouton();dit(matchMedia('(pointer:coarse)').matches?'Poussez le manche pour pédaler et tourner, tirez pour freiner. « À pied » pour descendre.':'Z pédaler, S freiner, Q et D tourner, Espace sonner, E descendre.',7);return true}
 function descend(){if(!selle)return;selle=false;s=0;B.G.rotation.z=.07;B.dirige(.35);
  for(const c of[-.75,.75]){const g=pied.clone();w.set(Math.cos(by)*c,0,-Math.sin(by)*c);pied.add(w);const a=pied.clone();pousse();const h=sous(pied.x,pied.y+1,pied.z);if(a.distanceTo(pied)<.12&&h!==null&&Math.abs(h-g.y)<.5){pied.y=h;break}pied.copy(g)}
  etat.v.set(0,0,0);bouton()}
 function pose(){const c=.55,sx=-Math.sin(by),sz=-Math.cos(by),a=sous(pied.x+sx*c,pied.y+.9,pied.z+sz*c)??pied.y,b=sous(pied.x-sx*c,pied.y+.9,pied.z-sz*c)??pied.y;return Math.atan2(lim(a-b,-.7,.7),2*c)}
 // --- conduite
 function roule(dt){
  const av=Math.min(1,(K.KeyW||K.ArrowUp?1:0)+Math.max(0,joy.y)),fr=Math.min(1,(K.KeyS||K.ArrowDown?1:0)+Math.max(0,-joy.y)),tg=lim((K.KeyD||K.ArrowRight?1:0)-(K.KeyA||K.ArrowLeft?1:0)+joy.x*Math.abs(joy.x),-1,1),mx=K.ShiftLeft||K.ShiftRight?7.5:5;
  // regard : la souris tourne la tête, le guidon tourne le vélo
  const m=Math.atan2(Math.sin(etat.lac-lacP),Math.cos(etat.lac-lacP));off=lim(off+m,-2.7,2.7);calme=Math.abs(m)>1e-4?0:calme+dt;if(calme>1.6&&s>1){const k=Math.exp(-dt*1.1);off*=k;etat.tan=-.12+(etat.tan+.12)*k}
  const g=9.81*Math.sin(pen);let a=0;
  if(fr>0){if(s>.05)a=-5*fr;else{s=Math.max(s-1.4*dt*fr,-.9)}}else{if(s<0)s=Math.min(0,s+3*dt);if(av>0&&s<mx*av)a=Math.min(4.4/Math.max(s,.9),1.7+Math.max(0,g))}
  if(s>0||av>0){a-=g+(s>.02?.1+.014*s*s:0);const n=s+a*dt;s=fr>0&&s>.05?Math.max(0,n):Math.max(0,n)}if(av===0&&fr===0&&s<.3&&s>0)s=Math.max(0,s-1.5*dt);if(s>8.5)s=8.5;
  const bm=Math.min(.62,Math.atan(1.1*3.6/Math.max(.5,s*s)));dl+=(-tg*bm-dl)*Math.min(1,dt*(s>3?4.5:6));const tr=Math.abs(s)>.5?s*Math.tan(dl)/1.1:-tg*1.15*Math.sign(s||1);by+=tr*dt;
  const sx=-Math.sin(by),sz=-Math.cos(by);
  // marches : le vélo ne les monte ni ne les descend
  if(s>.02){const h=sous(pied.x+sx*1.0,pied.y+1.2,pied.z+sz*1.0),d=h===null?-9:h-pied.y,e=d>0?(sous(pied.x+sx*.5,pied.y+1.2,pied.z+sz*.5)??pied.y)-pied.y:0;if(d<-.44||d>.44&&d<1.05&&e>.14&&e<.6){s=0;if(arrete<=0)dit(d>0?'Des marches. « À pied » pour descendre du vélo.':'Le sol s’arrête ici : passez à pied.');arrete=4}}arrete-=dt;
  const x0=pied.x,z0=pied.z,n=Math.max(1,Math.ceil(dt/.014)),t=dt/n;
  for(let i=0;i<n;i++){const ax=pied.x,az=pied.z;vy-=12*t;pied.x+=sx*s*t;pied.z+=sz*s*t;pied.y+=vy*t;pousse();pied.x+=sx*.52;pied.z+=sz*.52;const y=pied.y;pousse();pied.y=Math.min(pied.y,y+.02);pied.x-=sx*.52;pied.z-=sz*.52;
   const h=sous(pied.x,pied.y+.75,pied.z);if(h!==null&&h>=pied.y-(sol&&vy<=0?.32:0)){pied.y=h;vy=0;sol=true}else sol=false;
   if(s>.3){const r=((pied.x-ax)*sx+(pied.z-az)*sz)/t;if(r<s*.92)s=Math.max(0,s+(r-s)*Math.min(1,t*9))}}
  if(pied.y<-12){va(X.LIEUX[0]);return}if(dans(pied))bon.copy(pied);else{pied.copy(bon);s=0}
  if(interdit(pied)){pied.x=x0;pied.z=z0;s=0;descend();dit('Vélo interdit dans le jardin : on le laisse à la grille.',6);lacP=etat.lac;camera(0);return}
  pen+=(pose()-pen)*Math.min(1,dt*7);const pr=douce.matches?0:lim(-Math.atan(s*tr/9.81)*.8,-.3,.3);rou+=(-pr-rou)*Math.min(1,dt*5);yc+=(pied.y-yc)*Math.min(1,dt*(Math.abs(pied.y-yc)>.5?60:16));
  if(K.Space&&ts<=0)sonne();ts=Math.max(0,ts-dt);B.tinte(ts>0?Math.sin(ts*70)*.09*ts:0);
  B.G.position.set(pied.x,yc,pied.z);B.G.rotation.set(pen,by,rou);B.dirige(dl*.9);B.tourne(s*dt,av>0&&s>.1?s*dt*1.35:0);etat.lac=by+off;lacP=etat.lac;camera(dt)}
 function camera(){const tr=douce.matches||s<.6?0:(Math.sin(X.temps()*31)*.5+Math.sin(X.temps()*47.3)*.5)*.0017*Math.min(1,s/4);B.G.updateMatrixWorld();o.set(0,1.54+tr,.42).applyMatrix4(B.G.matrixWorld);cam.position.copy(o);cam.rotation.set(lim(etat.tan+pen*.85*Math.cos(off),-1.45,1.45),etat.lac,rou*.55*Math.cos(off))}
 // --- fil au sol : quelques pavés ocres devant soi
 const NB=22,FI=new T.InstancedMesh(new T.CircleGeometry(.13,20).rotateX(-Math.PI/2),new T.MeshBasicMaterial({color:0xf0a02c,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-4}),NB);FI.frustumCulled=false;FI.visible=false;sc.add(FI);const mm=new T.Matrix4();
 function carte(e){const d=ETAPES[e];$('#e-n').textContent=`${e+1} sur 8`;$('#e-t').textContent=d.n;$('#e-p').textContent=d.t;$('#e-i').textContent=d.i;const f=$('#e-suite');f.textContent=e<7?`Continuer vers ${ETAPES[e+1].n}`:'Voir mon carnet';$('#etape').showPopover?.();$('#annonce').textContent=`Étape ${e+1} sur 8, ${d.n}. ${d.t} ${d.i}`}
 const ferme=()=>{const e=$('#etape');if(e.matches(':popover-open')){e.hidePopover();return true}return false};
 function suite(){ferme();if(S.e>=8){$('#p-bal').showPopover();liste()}cv.focus()}
 // place le visiteur au départ de l'étape e (0 à 7), tourné vers la suite
 function depart(e,avecCarte,charge){const i=fins[e],p=P[i],q=P[Math.min(P.length-1,i+6)],r=e<7?q:P[i-6].clone().sub(p).multiplyScalar(-1).add(p);selle=false;const at=va([ETAPES[e].n,...X.local(p),...X.local(r),0,0]);/* quartier pas encore chargé : on part quand le sol est là */if(at?.then&&!charge){at.then(()=>depart(e,avecCarte,true));return}pied.copy(p);const h=sous(p.x,p.y+1.2,p.z);if(h!==null)pied.y=h;bon.copy(pied);etat.lac=Math.atan2(-(r.x-p.x),-(r.z-p.z));etat.tan=0;ip=i;actif=true;S.e=e+(avecCarte?1:0);garde();if(!ETAPES[Math.min(7,e+(avecCarte?1:0))].pied||e===5)monte();else{bouton()}if(avecCarte){const c=ETAPES[e].v;if(c){w.copy(M(...c)).sub(pied);etat.tan=lim(Math.atan2(w.y-1.6,Math.hypot(w.x,w.z)),-.3,.5);const l=Math.atan2(-w.x,-w.z);if(selle){off=lim(Math.atan2(Math.sin(l-by),Math.cos(l-by)),-2.7,2.7);etat.lac=by+off;calme=-1}else etat.lac=l;lacP=etat.lac}carte(e)}document.body.classList.add('balade');liste();cv.focus()}
 function commence(){if(S.e>=8){S={e:0,t:S.t}}depart(Math.max(0,S.e-1),S.e===0||S.e===1)}
 function arret(){actif=false;ferme();FI.visible=false;document.body.classList.remove('balade');liste()}
 // --- suivi du parcours
 function suit(dt,t){
  const vue=!etat.maq&&!etat.film;FI.visible=false;if(!selle&&B.G.visible&&etat.maq)B.G.visible=true;
  if(vue)cherche(dt);$('#loupe').hidden=!vue||!cible;if(!actif||!vue||S.e>=8){$('#cap').hidden=true;return}
  const a=fins[S.e-1]??0,b=fins[S.e];let m=1e9,k=ip;for(let i=Math.max(a,ip-12);i<=Math.min(b,ip+40);i++){const d=(P[i].x-pied.x)**2+(P[i].z-pied.z)**2;if(d<m){m=d;k=i}}if(m>400)for(let i=a;i<=b;i++){const d=(P[i].x-pied.x)**2+(P[i].z-pied.z)**2;if(d<m){m=d;k=i}}ip=k;m=Math.sqrt(m);
  const reste=cum[b]-cum[k]+m;
  if(cum[b]-cum[k]<6&&m<6&&Math.abs(P[k].y-pied.y)<4){const e=S.e;S.e=e+1;garde();carte(e);liste();return}
  // cap : point situé 9 m plus loin sur le tracé, ou retour vers lui
  let j=k;while(j<b&&cum[j]-cum[k]<(m>12?0:9))j++;const h=Math.atan2(P[j].x-cam.position.x,-(P[j].z-cam.position.z)),r=h+etat.lac;$('#cap').hidden=false;$('#cap svg').style.rotate=`${r}rad`;const x=`${ETAPES[S.e].n}`,y=reste>=100?`${Math.round(reste/10)*10} m`:`${Math.round(reste)} m`;if($('#c-n').textContent!==x)$('#c-n').textContent=x;if($('#c-d').textContent!==y)$('#c-d').textContent=y;
  FI.visible=true;const d0=cum[k]+(selle?3.2:2);let q=k;for(let i=0;i<NB;i++){const c=(Math.ceil(d0/1.5)+i)*1.5;while(q<b&&cum[q+1]<c)q++;if(q>=b||c>cum[b]){mm.makeScale(0,0,0)}else{const u=(c-cum[q])/(cum[q+1]-cum[q]||1),z=lim((NB-i)/8,.0,1);mm.makeScale(z,z,z);mm.setPosition(P[q].x+(P[q+1].x-P[q].x)*u,Math.max(P[q].y,P[q+1].y)*.5+Math.min(P[q].y,P[q+1].y)*.5+.05,P[q].z+(P[q+1].z-P[q].z)*u)}FI.setMatrixAt(i,mm)}FI.instanceMatrix.needsUpdate=true}
 // --- chasse aux détails : il suffit de les regarder un instant
 let cible=null,vu=0,im=0;const vis=(d,q)=>{const L=q.distanceTo(cam.position);if(L>d.d)return false;ray.origin.copy(cam.position);ray.direction.copy(q).sub(cam.position).normalize();const h=sonde(ray);return!h||h.distance>L-d.r*1.6-.6};
 function cherche(dt){cam.getWorldDirection(f);if(++im%6===0){let best=null,bm=.42;for(const d of DETAILS){if(S.t.includes(d.k))continue;if(d.loin&&!(actif&&S.e>=7||S.e>=8))continue;for(const q of d.q){const L=q.distanceTo(cam.position);if(L>d.d)continue;w.copy(q).sub(cam.position).divideScalar(L);const a=Math.acos(lim(w.dot(f),-1,1));if(a<bm&&vis(d,q)){bm=a;best={d,q,L}}}}if(best?.d!==cible?.d)vu=0;cible=best}
  if(!cible)return;w.copy(cible.q).sub(cam.position).normalize();const a=Math.acos(lim(w.dot(f),-1,1)),ok=a<Math.max(.075,cible.d.r/cible.L);vu=ok?vu+dt:Math.max(0,vu-dt*2);const l=$('#loupe');l.style.setProperty('--p',lim(vu/.9,0,1));l.style.opacity=lim(1.25-a/.42,.25,1);
  if(vu>.9){S.t.push(cible.d.k);garde();$('#t-n').textContent=`${S.t.length} sur 10`;$('#t-t').textContent=cible.d.n;$('#t-p').textContent=cible.d.f;$('#trouve').classList.add('la');clearTimeout(tFa);tFa=setTimeout(()=>$('#trouve').classList.remove('la'),7500);if(S.t.length===10)dit('Les dix détails sont dans votre carnet.',8);cible=null;vu=0;liste()}}
 // --- panneau « Balade »
 function liste(){$('#b-go').textContent=actif?'Arrêter la balade':S.e>=8?'Refaire la balade':S.e>0?`Reprendre à l'étape ${S.e}`:'Commencer la balade';$('#b-zero').hidden=!(S.e||S.t.length);
  $('#l-et').replaceChildren(...ETAPES.map((e,i)=>{const l=document.createElement('li'),b=document.createElement('button');b.type='button';b.textContent=e.n;if(i<S.e){const x=document.createElement('span');x.className='ok';x.textContent='vu';b.append(x)}b.onclick=()=>{$('#p-bal').hidePopover();ferme();depart(i,true)};l.append(b);return l}));
  $('#n-de').textContent=`${S.t.length} sur 10`;$('#l-de').replaceChildren(...DETAILS.map(d=>{const l=document.createElement('li'),k=S.t.includes(d.k);l.className=k?'oui':'';if(k){const b=document.createElement('strong');b.textContent=d.n;l.append(b,' '+d.f)}else l.textContent=d.c;return l}))}
 $('#b-go').onclick=()=>{$('#p-bal').hidePopover();if(actif)arret();else commence()};$('#b-zero').onclick=()=>{S={e:0,t:[]};garde();arret()};$('#e-suite').onclick=suite;$('#e-x').onclick=()=>{ferme();cv.focus()};$('#b-velo').onclick=()=>{if(selle&&etat.maq)X.mode(false);else selle?descend():monte();cv.focus()};
 addEventListener('keydown',e=>{if(e.repeat||e.ctrlKey||e.metaKey||e.altKey||etat.maq||etat.film||e.target.matches('input,button,a,dialog:modal *'))return;if(e.code==='KeyE')selle?descend():monte();if(e.code==='Enter'||e.code==='Escape'){if($('#etape').matches(':popover-open')){e.preventDefault();e.code==='Enter'?suite():ferme()}}});
 liste();
 return{dit,get selle(){return selle},roule,suit,monte,descend,depart,arret,liste,B,P,fins,cum,DETAILS,vis,interdit,get e(){return S},get vit(){return s},set vit(v){s=v},get by(){return by},set by(v){by=v;etat.lac=v+off;lacP=etat.lac},
  // après un saut vers un autre lieu : le vélo suit s'il a le droit d'y être
  saute(){if(selle){selle=false;if(!monte())B.G.visible=false}bouton()},pied(){if(selle){if(etat.maq)X.mode(false);descend()}else if(etat.maq)X.mode(false);else return false;return true}}}
