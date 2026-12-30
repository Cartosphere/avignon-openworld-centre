// Paliers de rendu : téléphone, standard, ultra. Choix automatique, réglable dans « Lumière » ou par ?qualite=leger|standard|ultra
export const PALIERS={
 leger:{nom:'leger',px:.95e6,prMax:1.5,prMin:.55,msaa:0,ombre:1536,ombre2:1024,portee:70,tex:.5,sols:512,feuille:.42,d0:13,kmin:.05,rap:.5,arbre:[-1,40],arbreMax:900,rayon:110,garde:220,ao:0,bloom:true,smaa:true,miroir:.35,sonde:45,cube:96,relais:9,lampes:70},
 standard:{nom:'standard',px:2.6e6,prMax:1.5,prMin:.7,msaa:4,ombre:4096,ombre2:4096,portee:95,tex:1,sols:2048,feuille:1,d0:30,kmin:.09,rap:1,arbre:[120,600],arbreMax:9e9,rayon:320,garde:800,ao:14,bloom:true,smaa:true,miroir:.5,sonde:7,cube:256,relais:16,lampes:260},
 ultra:{nom:'ultra',px:8.3e6,prMax:2,prMin:1,msaa:4,ombre:8192,ombre2:4096,portee:95,tex:1,sols:2048,feuille:1,d0:60,kmin:.18,rap:1.35,arbre:[500,1500],arbreMax:9e9,rayon:650,garde:1e9,ao:28,bloom:true,smaa:true,miroir:1,sonde:5,cube:512,relais:30,lampes:260}};
const tactile=matchMedia('(pointer:coarse)').matches,demande=new URLSearchParams(location.search).get('qualite');
let garde=null;try{garde=localStorage.getItem('qualite')}catch{}
export const CHOIX=Object.hasOwn(PALIERS,demande??'')?demande:Object.hasOwn(PALIERS,garde??'')?garde:'auto';
export const Q=PALIERS[CHOIX!=='auto'?CHOIX:tactile||innerWidth<700||(navigator.deviceMemory??8)<4?'leger':'standard'];
export const retient=n=>{try{n==='auto'?localStorage.removeItem('qualite'):localStorage.setItem('qualite',n)}catch{}};
/** définition de départ : jamais plus de Q.px points à calculer */
export const definition=(w,h)=>Math.max(Q.prMin,Math.min(devicePixelRatio,Q.prMax,Math.sqrt(Q.px/(w*h))));
/** garde la fluidité : la définition baisse ou remonte par petits pas selon la durée réelle des images */
export class Regulateur{constructor(fixe){this.m=0;this.t=0;this.k=1;this.haut=0;this.fixe=fixe}
 suit(dt){if(document.hidden||dt<=0||dt>.2){this.t=0;return 0}this.m=this.m?this.m+(dt-this.m)*.06:dt;this.t+=dt;if(this.t<1.6)return 0;this.t=0;const but=Q.nom==='leger'?1/30:1/40;
  if(this.m>but*1.12&&this.k>.5){this.k=Math.max(.5,this.k*Math.max(.8,Math.sqrt(but/this.m)));this.haut=0;this.m=0;return this.k}
  if(this.m<but*.62&&this.k<1&&++this.haut>4){this.k=Math.min(1,this.k*1.1);this.haut=0;this.m=0;return this.k}return 0}}
