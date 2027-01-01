// Paliers de rendu : téléphone, standard, ultra. Choix automatique, réglable dans « Lumière » ou par ?qualite=leger|standard|ultra
export const PALIERS={
 leger:{nom:'leger',px:.95e6,prMax:1.5,prMin:.55,msaa:0,ombre:1536,ombre2:1024,portee:70,tex:.5,sols:512,feuille:.42,d0:13,kmin:.05,rap:.5,arbre:[-1,40],arbreMax:900,rayon:110,garde:220,ao:0,bloom:true,smaa:true,miroir:.35,sonde:45,cube:96,relais:9,lampes:70},
 standard:{nom:'standard',px:2.6e6,prMax:1.5,prMin:.7,msaa:4,ombre:4096,ombre2:4096,portee:95,tex:1,sols:2048,feuille:1,d0:30,kmin:.09,rap:1,arbre:[120,600],arbreMax:9e9,rayon:320,garde:800,ao:14,bloom:true,smaa:true,miroir:.5,sonde:7,cube:256,relais:16,lampes:260},
 ultra:{nom:'ultra',px:8.3e6,prMax:2,prMin:1,msaa:4,ombre:8192,ombre2:4096,portee:95,tex:1,sols:2048,feuille:1,d0:60,kmin:.18,rap:1.35,arbre:[500,1500],arbreMax:9e9,rayon:650,garde:1e9,ao:28,bloom:true,smaa:true,miroir:1,sonde:5,cube:512,relais:30,lampes:260}};
// Sur téléphone, les mêmes noms avec un budget de mémoire : un navigateur mobile ferme la page bien avant la limite de la carte graphique
const TEL={
 standard:{px:1.5e6,prMax:2,prMin:.6,msaa:0,ombre:2560,ombre2:1024,portee:85,tex:.5,sols:1024,feuille:.7,d0:20,kmin:.07,rap:.8,arbre:[30,160],arbreMax:2500,rayon:150,garde:250,ao:8,sonde:20,cube:128,relais:12,lampes:110},
 ultra:{px:2.4e6,prMax:2.5,prMin:.7,msaa:0,ombre:3072,ombre2:2048,txMax:2048,sols:1024,feuille:1,d0:30,kmin:.09,rap:1,arbre:[120,420],arbreMax:6000,rayon:170,garde:250,ao:14,miroir:.5,sonde:10,cube:256,relais:16,lampes:160}};
const tactile=matchMedia('(pointer:coarse)').matches,demande=new URLSearchParams(location.search).get('qualite');
if(tactile)for(const n in TEL)Object.assign(PALIERS[n],TEL[n],{tel:true});
export const retient=n=>{try{n==='auto'?localStorage.removeItem('qualite'):localStorage.setItem('qualite',n)}catch{}};
const DESSOUS={ultra:'standard',standard:'leger'};
/** la carte graphique a lâché : un palier plus bas, annoncé au retour ; faux si l'on est déjà au plus bas */
export const baisse=()=>{const v=DESSOUS[Q.nom];if(!v)return false;retient(v);try{sessionStorage.setItem('chute',Q.nom+'|'+v)}catch{}const u=new URL(location);u.searchParams.delete('qualite');history.replaceState(null,'',u);location.reload();return true};
// page tuée par le système sans prévenir (mémoire) : la marque posée pendant la visite est encore là au retour
let perdu=null;try{perdu=localStorage.getItem('essai');localStorage.removeItem('essai');if(tactile&&DESSOUS[perdu]){retient(DESSOUS[perdu]);sessionStorage.setItem('chute',perdu+'|'+DESSOUS[perdu])}else perdu=null}catch{}
let garde=null;try{garde=localStorage.getItem('qualite')}catch{}
export const CHOIX=!perdu&&Object.hasOwn(PALIERS,demande??'')?demande:Object.hasOwn(PALIERS,garde??'')?garde:'auto';
export const Q=PALIERS[CHOIX!=='auto'?CHOIX:tactile||innerWidth<700||(navigator.deviceMemory??8)<4?'leger':'standard'];
if(tactile&&DESSOUS[Q.nom]){const m=()=>{try{document.hidden?localStorage.removeItem('essai'):localStorage.setItem('essai',Q.nom)}catch{}};m();document.addEventListener('visibilitychange',m);addEventListener('pagehide',()=>{try{localStorage.removeItem('essai')}catch{}})}
/** message à afficher une fois après un changement de palier subi */
export const chute=()=>{let c=null;try{c=sessionStorage.getItem('chute');sessionStorage.removeItem('chute')}catch{}if(!c)return'';const N={ultra:'ultra',standard:'standard',leger:'légère'},[a,b]=c.split('|');return`La qualité ${N[a]} demandait trop de mémoire à cet appareil : la visite continue en ${N[b]}.`};
/** définition de départ : jamais plus de Q.px points à calculer */
export const definition=(w,h)=>Math.max(Q.prMin,Math.min(devicePixelRatio,Q.prMax,Math.sqrt(Q.px/(w*h))));
/** garde la fluidité : la définition baisse ou remonte par petits pas selon la durée réelle des images */
export class Regulateur{constructor(fixe){this.m=0;this.t=0;this.k=1;this.haut=0;this.fixe=fixe}
 suit(dt){if(document.hidden||dt<=0||dt>.2){this.t=0;return 0}this.m=this.m?this.m+(dt-this.m)*.06:dt;this.t+=dt;if(this.t<1.6)return 0;this.t=0;const but=Q.nom==='leger'||Q.tel?1/30:1/40;
  if(this.m>but*1.12&&this.k>.5){this.k=Math.max(.5,this.k*Math.max(.8,Math.sqrt(but/this.m)));this.haut=0;this.m=0;return this.k}
  if(this.m<but*.62&&this.k<1&&++this.haut>4){this.k=Math.min(1,this.k*1.1);this.haut=0;this.m=0;return this.k}return 0}}
