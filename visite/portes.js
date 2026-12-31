// Portes de la ville : une douzaine de modèles d'après les types avignonnais (cochère, bourgeoise à fonte, provençale cloutée, mi-vitrée…),
// répartis selon la taille du percement. Chaque sommet porte (matière, teinte) ; la couleur du bois vient de l'instance.
import * as T from 'three';
const BOIS=0,VERRE=1,FER=2,LAITON=3,PIERRE=4,LAQUE=5;
// repère d'un modèle : x sortant, y en largeur, z en hauteur, en mètres pour la taille nominale ; ramené ensuite à 1 × 1
class Dessin{
 constructor(l,h){this.l=l;this.h=h;this.P=[];this.C=[];this.I=[]}
 poly(P,m=BOIS,t=1){const n=this.P.length/3;for(const[x,y,z]of P){this.P.push(x,z/this.h,-y/this.l);this.C.push(m/8,t,z/this.h)}for(let i=1;i<P.length-1;i++)this.I.push(n,n+i,n+i+1);return this}
 plan(y0,y1,z0,z1,x,m,t){return this.poly([[x,y0,z0],[x,y1,z0],[x,y1,z1],[x,y0,z1]],m,t)}
 // pavé sans dos
 pave(y0,y1,z0,z1,x0,x1,m=BOIS,t=1){this.plan(y0,y1,z0,z1,x1,m,t);this.poly([[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1]],m,t*.9);this.poly([[x1,y1,z0],[x0,y1,z0],[x0,y1,z1],[x1,y1,z1]],m,t*.9);this.poly([[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]],m,t);return this.poly([[x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0]],m,t*.7)}
 // suite de rectangles emboîtés [retrait, saillie, teinte] : moulure, gorge, plate-bande
 emboite(y0,y1,z0,z1,S,fond=true,m=BOIS){const R=S.map(([r,x,t])=>[[x,y0+r,z0+r],[x,y1-r,z0+r],[x,y1-r,z1-r],[x,y0+r,z1-r],t??1]);for(let i=0;i<R.length-1;i++)for(let k=0;k<4;k++){const a=R[i],b=R[i+1],j=(k+1)%4;this.poly([a[k],a[j],b[j],b[k]],m,b[4])}if(fond){const e=R.at(-1);this.poly(e.slice(0,4),m,e[4])}return this}
 panneau(y0,y1,z0,z1,x=.05){return this.emboite(y0,y1,z0,z1,[[0,x],[.012,x+.024],[.030,x+.018],[.042,x-.012,.55],[.056,x-.012,.72],[.095,x+.012]])}
 // ruban plat le long d'une ligne (y,z)
 ruban(L,e,x,m=FER,t=1){for(let i=0;i<L.length-1;i++){const[a,b]=L[i],[c,d]=L[i+1],q=Math.hypot(c-a,d-b)||1,u=-(d-b)/q*e/2,w=(c-a)/q*e/2;this.poly([[x,a+u,b+w],[x,a-u,b-w],[x,c-u,d-w],[x,c+u,d+w]].reverse(),m,t)}return this}
 volute(y,z,r,s,a,x,e=.012){const L=[];for(let i=0;i<=11;i++){const k=i/11,q=a+s*k*5.2,R=r*(1-k*.78);L.push([y+R*Math.cos(q),z+R*Math.sin(q)])}return this.ruban(L,e,x)}
 clou(y,z,r,x,m=FER){const s=[x+r*.8,y,z],P=[0,1,2,3].map(i=>[x,y+r*Math.cos(i*Math.PI/2),z+r*Math.sin(i*Math.PI/2)]);for(let i=0;i<4;i++)this.poly([P[i],P[(i+1)%4],s],m);return this}
 disque(y,z,r,x0,x1,m,n=8){const p=i=>[y+r*Math.cos(i*2*Math.PI/n),z+r*Math.sin(i*2*Math.PI/n)];this.poly([...Array(n).keys()].map(i=>[x1,...p(i)]),m);for(let i=0;i<n;i++)this.poly([[x0,...p(i)],[x0,...p(i+1)],[x1,...p(i+1)],[x1,...p(i)]],m,.8);return this}
 anneau(y,z,r,e,x,m,n=10){const p=(i,R)=>[y+R*Math.cos(i*2*Math.PI/n),z+R*Math.sin(i*2*Math.PI/n)];for(let i=0;i<n;i++)this.poly([[x,...p(i,r-e)],[x,...p(i,r+e)],[x,...p(i+1,r+e)],[x,...p(i+1,r-e)]],m);return this}
 // seuil de pierre usé, dans l'épaisseur du mur
 seuil(){const y=this.l/2;return this.pave(-y,y,-.12,.035,-.02,.235,PIERRE,1)}
 bati(e=.055,x=.07){const y=this.l/2;this.pave(-y,-y+e,0,this.h,0,x);this.pave(y-e,y,0,this.h,0,x);return this.pave(-y+e,y-e,this.h-e,this.h,0,x)}
 poignee(y,s=1,z=1.03,m=LAITON){this.pave(y-.022,y+.022,z-.11,z+.10,.05,.058,m);this.disque(y,z+.02,.026,.058,.105,m);this.poly([[.0595,y-.006,z-.07],[.0595,y+.006,z-.07],[.0595,y+.006,z-.045],[.0595,y-.006,z-.045]],FER,.3);return this}
 bequille(y,s,z=1.03,m=FER){this.pave(y-.02,y+.02,z-.12,z+.09,.05,.057,m);return this.pave(Math.min(y,y+s*.12),Math.max(y,y+s*.12),z+.012,z+.034,.085,.105,m)}
 heurtoir(y,z){this.disque(y,z,.035,.05,.075,FER);return this.anneau(y,z-.075,.055,.009,.082,FER)}
 fente(y,z){return this.pave(y-.13,y+.13,z-.03,z+.03,.05,.058,LAITON).pave(y-.10,y+.10,z-.011,z+.011,.058,.060,FER,.25)}
 plinthe(y0,y1,h=.17){return this.pave(y0,y1,.01,h,.05,.066).poly([[.066,y0,h],[.066,y1,h],[.05,y1,h+.02],[.05,y0,h+.02]])}
 fin(){const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(this.P),3));g.setAttribute('color',new T.BufferAttribute(new Float32Array(this.C),3));g.setIndex(this.I);return g}}
const cad=(D,y0,y1,z0,z1,e,x=.05,m=BOIS)=>{D.pave(y0,y0+e,z0,z1,0,x,m);D.pave(y1-e,y1,z0,z1,0,x,m);D.pave(y0+e,y1-e,z0,z0+e,0,x,m);return D.pave(y0+e,y1-e,z1-e,z1,0,x,m)};
const vitre=(D,y0,y1,z0,z1)=>D.plan(y0,y1,z0,z1,.027,VERRE) /* devant la silhouette lointaine, à 22 mm */;
const plein=(D,y0,y1,z0,z1)=>D.plan(y0,y1,z0,z1,.05,BOIS);
// traverse d'imposte moulurée
const traverse=(D,z,e=.09)=>{const y=D.l/2-.05;D.pave(-y,y,z,z+e,0,.085);return D.pave(-y,y,z+e*.55,z+e,.085,.115)};
// imposte rectangulaire à fers verticaux ou à volutes ; en arc : rayons autour du centre de la naissance
const imposte=(D,z0,k)=>{const y=D.l/2-.055,z1=D.h-.055;vitre(D,-y,y,z0,z1);if(k==='arc'){const r=y,f=(z1-z0)/r;D.anneau;for(let i=1;i<8;i++){const a=i*Math.PI/8;D.ruban([[.22*r*Math.cos(a),z0+.22*r*f*Math.sin(a)],[r*1.02*Math.cos(a),z0+r*1.02*f*Math.sin(a)]],.016,.036)}for(const q of[.22,.62,.93]){const L=[];for(let i=0;i<=14;i++){const a=i*Math.PI/14;L.push([q*r*Math.cos(a),z0+q*r*f*Math.sin(a)])}D.ruban(L,.018,.040)}for(let i=0;i<8;i++){const a=(i+.5)*Math.PI/8,p=.77*r;D.volute(p*Math.cos(a),z0+p*f*Math.sin(a),.09*r,i%2?1:-1,a,.038,.01)}}
 else if(k==='volutes'){const n=Math.max(2,Math.round(2*y/.34)),h=(z1-z0)/2;for(let i=0;i<n;i++){const c=-y+(i+.5)*2*y/n,r=Math.min(h*.42,y/n*.8);D.volute(c,z0+h*.55,r,i%2?1:-1,Math.PI/2,.036);D.volute(c,z0+h*1.45,r,i%2?-1:1,-Math.PI/2,.036)}for(let i=1;i<n;i++)D.ruban([[-y+i*2*y/n,z0],[-y+i*2*y/n,z1]],.014,.034)}
 else if(k==='petits')for(let i=1;i<3;i++)D.pave(-y+i*2*y/3-.014,-y+i*2*y/3+.014,z0,z1,0,.045);
 else for(let i=1;i<7;i++)D.ruban([[-y+i*2*y/7,z0],[-y+i*2*y/7,z1]],.016,.036);return D};
// panneau vitré défendu par une fonte ajourée : barreaux, volutes en miroir et rosace
const fonte=(D,y0,y1,z0,z1)=>{vitre(D,y0,y1,z0,z1);const c=(y0+y1)/2,w=(y1-y0)/2,h=z1-z0,x=.052;for(const y of[y0+.012,y1-.012])D.ruban([[y,z0],[y,z1]],.022,x);for(const z of[z0+.012,z1-.012,z0+h*.16,z1-h*.16])D.ruban([[y0,z],[y1,z]],.018,x);for(const s of[-1,1]){D.ruban([[c+s*w*.34,z0+h*.16],[c+s*w*.34,z1-h*.16]],.013,x);for(const[z,a]of[[z0+h*.27,1],[z1-h*.27,-1]]){D.volute(c+s*w*.5,z,w*.36,s*a,a>0?-Math.PI/2:Math.PI/2,x+.004,.013)}D.volute(c+s*w*.5,z0+h*.08,w*.3,s,0,x+.002,.01);D.volute(c+s*w*.5,z1-h*.08,w*.3,-s,0,x+.002,.01)}D.disque(c,(z0+z1)/2,w*.26,x,x+.022,FER);D.anneau(c,(z0+z1)/2,w*.46,.010,x+.006,FER);for(const s of[-1,1])D.ruban([[c,(z0+z1)/2+s*w*.46],[c,s>0?z1-h*.16:z0+h*.16]],.016,x);return D};
const planches=(D,y0,y1,z0,z1,n)=>{D.plan(y0,y1,z0,z1,.03,BOIS,.35);for(let i=0;i<n;i++){const a=y0+(y1-y0)*i/n+.004,b=y0+(y1-y0)*(i+1)/n-.004,t=.88+.2*((i*37+11)%17)/17;D.poly([[.05,a+.006,z0],[.05,b-.006,z0],[.05,b-.006,z1],[.05,a+.006,z1]],BOIS,t);D.poly([[.034,a,z0],[.05,a+.006,z0],[.05,a+.006,z1],[.034,a,z1]],BOIS,t*.7);D.poly([[.05,b-.006,z0],[.034,b,z0],[.034,b,z1],[.05,b-.006,z1]],BOIS,t*.7)}return D};
const penture=(D,y,s,l,z)=>{D.pave(Math.min(y,y+s*l),Math.max(y,y+s*l),z-.022,z+.022,.05,.058,FER);D.poly(s>0?[[.058,y+l,z-.022],[.055,y+l+.07,z],[.058,y+l,z+.022]]:[[.058,y-l,z+.022],[.055,y-l-.07,z],[.058,y-l,z-.022]],FER);for(let i=0;i<4;i++)D.clou(y+s*(l*(i+.4)/4),z,.012,.058);return D};
const M={
 // ---- simples, un vantail
 s_panneaux(){const D=new Dessin(1.1,2.2).seuil().bati();plein(D,-.5,.5,0,2.15);D.plinthe(-.49,.49);for(const s of[-1,1]){const a=s<0?-.45:.03,b=s<0?-.03:.45;D.panneau(a,b,.24,.86);D.panneau(a,b,.98,1.18);D.panneau(a,b,1.30,2.08)}return D.poignee(.455).fente(0,.92)},
 s_grand(){const D=new Dessin(1.1,2.2).seuil().bati();plein(D,-.5,.5,0,2.15);D.plinthe(-.49,.49);D.panneau(-.42,.42,.25,.88);D.panneau(-.42,.42,1.12,2.07);D.heurtoir(0,1.52);return D.poignee(.44,1,1.0)},
 s_cloutee(){const D=new Dessin(1.1,2.2).seuil();planches(D,-.55,.55,.01,2.2,6);for(const z of[.28,1.02,1.88]){penture(D,-.54,1,.78,z)}for(let i=0;i<6;i++)for(let j=0;j<10;j++){const z=.12+j*.215;if([.28,1.02,1.88].every(q=>Math.abs(q-z)>.06))D.clou(-.458+i*.1833,z,.015,.05)}D.disque(.40,1.18,.05,.05,.056,FER);return D.anneau(.40,1.10,.05,.008,.068,FER)},
 s_imposte(){const D=new Dessin(1.1,2.5).seuil().bati();plein(D,-.5,.5,0,2.02);traverse(D,2.0);imposte(D,2.09,'barreaux');D.plinthe(-.49,.49);D.panneau(-.43,-.03,.24,1.0);D.panneau(.03,.43,.24,1.0);D.panneau(-.43,.43,1.13,1.33);D.panneau(-.43,-.03,1.46,1.94);D.panneau(.03,.43,1.46,1.94);return D.poignee(.455,1,1.04)},
 s_fonte(){const D=new Dessin(1.1,2.2).seuil().bati();plein(D,-.5,.5,0,.98);plein(D,-.5,-.34,.98,2.15);plein(D,.34,.5,.98,2.15);plein(D,-.34,.34,2.0,2.15);D.plinthe(-.49,.49);D.panneau(-.42,.42,.25,.88);D.emboite(-.36,.36,.98,2.02,[[0,.05],[.012,.072],[.03,.06],[.036,.027,.6]],false);fonte(D,-.325,.325,1.015,1.985);return D.poignee(.44,1,1.0)},
 // ---- portes légères : à carreaux, métallique récente
 v_carreaux(){const D=new Dessin(1.1,2.2).seuil().bati();cad(D,-.5,.5,0,2.15,.10);plein(D,-.4,.4,.1,.78);D.pave(-.4,.4,.76,.86,0,.055);D.panneau(-.38,.38,.17,.72);vitre(D,-.4,.4,.86,2.05);for(const y of[-.133,.133])D.pave(y-.012,y+.012,.86,2.05,0,.04);for(const z of[1.26,1.65])D.pave(-.4,.4,z-.012,z+.012,0,.04);return D.bequille(.45,-1)},
 v_metal(){const D=new Dessin(1.1,2.2).seuil();cad(D,-.55,.55,0,2.2,.05,.07,LAQUE);cad(D,-.49,.49,.02,2.14,.07,.06,LAQUE);vitre(D,-.42,.42,.09,2.07);D.pave(-.42,.42,.82,.90,0,.05,LAQUE);for(const z of[.62,1.42])D.pave(.36,.40,z-.02,z+.02,.05,.10,FER,1.6);return D.pave(.365,.395,.5,1.55,.10,.13,FER,1.8)},
 v_tole(){const D=new Dessin(1.1,2.2).seuil();cad(D,-.55,.55,0,2.2,.05,.07,LAQUE);D.plan(-.5,.5,.01,2.15,.05,LAQUE);for(let i=0;i<4;i++){const y=-.375+i*.25;D.emboite(y-.10,y+.10,.14,2.03,[[0,.05],[.02,.062]],true,LAQUE)}return D.bequille(.44,-1,1.03)},
 // ---- bourgeoises, deux vantaux
 c_fonte(){const D=new Dessin(1.3,2.9).seuil().bati(.06);const zi=2.32;traverse(D,zi);imposte(D,zi+.09,'volutes');for(const s of[-1,1]){const a=s<0?-.59:.012,b=s<0?-.012:.59;plein(D,a,b,0,.95);plein(D,a,b,2.16,zi);plein(D,a,a+.09,.95,2.16);plein(D,b-.09,b,.95,2.16);D.plinthe(a,b);D.panneau(a+.07,b-.07,.26,.84);D.emboite(a+.085,b-.085,.95,2.18,[[0,.05],[.012,.074],[.03,.06],[.036,.027,.6]],false);fonte(D,a+.121,b-.121,.986,2.144)}D.pave(-.028,.028,.02,zi,.05,.082);D.disque(0,zi-.06,.034,.082,.094,BOIS);return D.disque(.07,1.02,.028,.05,.105,LAITON)},
 c_panneaux(){const D=new Dessin(1.3,2.9).seuil().bati(.06);const zi=2.3;traverse(D,zi);imposte(D,zi+.09,'petits');for(const s of[-1,1]){const a=s<0?-.59:.012,b=s<0?-.012:.59;plein(D,a,b,0,zi);D.plinthe(a,b,.2);D.panneau(a+.07,b-.07,.29,.92);D.panneau(a+.07,b-.07,1.03,1.27);D.panneau(a+.07,b-.07,1.38,2.2)}D.pave(-.03,.03,.02,zi,.05,.086);D.heurtoir(.31,1.16);return D.disque(-.09,1.15,.03,.05,.11,LAITON).fente(-.30,1.15)},
 c_etroite(){const D=new Dessin(1.2,2.9).seuil().bati();const zi=2.36;traverse(D,zi);imposte(D,zi+.09,'barreaux');plein(D,-.55,.55,0,zi);D.plinthe(-.54,.54);D.panneau(-.45,.45,.26,.92);for(const s of[-1,1])D.panneau(s<0?-.45:.03,s<0?-.03:.45,1.06,2.24);D.heurtoir(0,1.62);return D.poignee(.49,1,1.02)},
 c_arc(){const D=new Dessin(1.8,3.0).seuil().bati(.06);const zi=1.80;traverse(D,zi-.09);imposte(D,zi,'arc');const z=zi-.09;for(const s of[-1,1]){const a=s<0?-.84:.012,b=s<0?-.012:.84;plein(D,a,b,0,z);D.plinthe(a,b,.2);D.panneau(a+.08,b-.08,.28,.78);D.panneau(a+.08,b-.08,.90,1.62)}D.pave(-.034,.034,.02,z,.05,.09);D.heurtoir(.42,1.0);return D.disque(-.09,.98,.032,.05,.11,LAITON)},
 // ---- cochères : grands panneaux, portillon ; ou ais cloutés
 g_cochere(){const D=new Dessin(2.6,3.6).seuil().bati(.09,.09);const zi=2.86;traverse(D,zi,.12);imposte(D,zi+.12,'volutes');for(const s of[-1,1]){const a=s<0?-1.21:.014,b=s<0?-.014:1.21;plein(D,a,b,0,zi);D.plinthe(a,b,.30);D.panneau(a+.12,b-.12,.42,1.06);D.panneau(a+.12,b-.12,1.20,1.46);D.panneau(a+.12,b-.12,1.60,2.72);for(const z of[.36,1.13,1.53,2.79])for(let i=0;i<5;i++)D.clou(a+.13+(b-a-.26)*i/4,z,.018,.05)}D.pave(-.045,.045,.02,zi,.05,.10);for(const[y0,y1,z0,z1]of[[.10,.106,.05,2.05],[1.12,1.126,.05,2.05]])D.pave(y0,y1,z0,z1,.049,.052,BOIS,.2);D.heurtoir(-.61,1.33);D.disque(-.13,1.18,.036,.05,.12,LAITON);return D.bequille(.17,1,1.05).fente(.62,1.33)},
 g_cloutee(){const D=new Dessin(2.6,3.4).seuil().bati(.09,.09);for(const s of[-1,1]){const a=s<0?-1.21:.01,b=s<0?-.01:1.21;planches(D,a,b,.01,3.31,7);for(const z of[.35,1.25,2.2,3.0]){penture(D,s<0?a:b,-s,.92,z)}for(let i=0;i<7;i++)for(let j=0;j<11;j++){const z=.15+j*.30;if([.35,1.25,2.2,3.0].every(q=>Math.abs(q-z)>.07))D.clou(a+(b-a)*(i+.5)/7,z,.02,.05)}}D.pave(-.04,.04,.02,3.3,.05,.085);D.heurtoir(.30,1.55);return D.anneau(-.16,1.12,.06,.01,.07,FER)},
 g_arc(){const D=new Dessin(2.7,4.0).seuil().bati(.09,.09);const zi=2.40,z=zi-.12;traverse(D,z,.12);imposte(D,zi,'arc');for(const s of[-1,1]){const a=s<0?-1.26:.014,b=s<0?-.014:1.26;plein(D,a,b,0,z);D.plinthe(a,b,.28);D.panneau(a+.12,b-.12,.40,.98);D.panneau(a+.12,b-.12,1.12,2.14);for(let i=0;i<5;i++)D.clou(a+.13+(b-a-.26)*i/4,1.05,.018,.05)}D.pave(-.045,.045,.02,z,.05,.10);D.heurtoir(.64,1.42);return D.disque(-.13,1.08,.036,.05,.12,LAITON)}};
// plein cintre en pierre, repère 1 × 1 : naissance à .60, flèche .385 (mêmes cotes que l'ancien module)
const arc=()=>{const D=new Dessin(1,1),N=22,b=r=>i=>{const a=Math.PI*i/N;return[r*Math.cos(a),.60+(.385+(r-.5)*.62)*Math.sin(a)]};const k=b(.5);
 for(let i=0;i<N;i++){const p=k(i),q=k(i+1);D.poly([[.05,...p],[.05,p[0],1.],[.05,q[0],1.],[.05,...q]]);D.poly([[.05,...p],[.05,...q],[-.2,...q],[-.2,...p]],BOIS,.82)}
 for(const[r0,r1,x]of[[.5,.556,.085],[.556,.60,.115]]){const f=b(r0),g=b(r1);for(let i=0;i<N;i++){const t=(i%2?.97:1.);D.poly([[x,...f(i)],[x,...g(i)],[x,...g(i+1)],[x,...f(i+1)]],BOIS,t);D.poly([[x,...f(i+1)],[.05,...f(i+1)],[.05,...f(i)],[x,...f(i)]],BOIS,.8);if(r1>.57)D.poly([[x,...g(i)],[.02,...g(i)],[.02,...g(i+1)],[x,...g(i+1)]],BOIS,.9)}}
 for(const s of[-1,1]){const a=s<0?-.60:.5,c=s<0?-.5:.60;D.pave(a,c,0,.60,-.01,.075);D.pave(a-(s<0?.02:0),c+(s>0?.02:0),.565,.60,.075,.13);D.pave(a-(s<0?.015:0),c+(s>0?.015:0),0,.09,.075,.10)}
 D.pave(-.60,.60,1.,1.035,-.01,.07);D.poly([[.15,-.045,.965],[.15,.045,.965],[.15,.065,1.075],[.15,-.065,1.075]]);D.poly([[.02,-.045,.965],[.15,-.045,.965],[.15,-.065,1.075],[.02,-.065,1.075]],BOIS,.88);D.poly([[.15,.045,.965],[.02,.045,.965],[.02,.065,1.075],[.15,.065,1.075]],BOIS,.88);D.poly([[.15,-.065,1.075],[.15,.065,1.075],[.02,.065,1.075],[.02,-.065,1.075]]);
 const g=D.fin(),c=g.attributes.color.array;for(let i=0;i<c.length;i+=3)c[i]=c[i+2]=c[i+1];return g};let _arc;
export const cintre=()=>_arc??=arc();
const G=new Map(),modele=n=>{if(!G.has(n))G.set(n,M[n]().fin());return G.get(n)};
const h=(x,z,k)=>{const s=Math.sin(Math.round(x*4)*127.1+Math.round(z*4)*311.7+k*74.7)*43758.5453;return s-Math.floor(s)};
const tire=(L,u)=>{let s=0;for(const[,p]of L)s+=p;u*=s;for(const[n,p]of L){if((u-=p)<=0)return n}return L[0][0]};
// choix du modèle : taille du percement, arc éventuel, puis tirage fixe selon l'adresse
function choix(nom,l,H,arc,u){if(arc)return l>2.1?'g_arc':'c_arc';
 if(l>1.95)return tire([['g_cochere',3],['g_cloutee',1]],u);
 if(nom==='porte_c')return l>1.12?tire([['c_panneaux',3],['c_fonte',3],['c_etroite',2]],u):'c_etroite';
 if(nom==='porte_v')return tire([['v_carreaux',3],['v_metal',2],['v_tole',2],['s_fonte',2]],u);
 return H>2.38?'s_imposte':tire([['s_panneaux',4],['s_cloutee',3],['s_grand',3],['s_fonte',2]],u)}
/** répartit un lot de portes entre les modèles : appelle pose(nom, géométrie, données, début, nombre) */
export function repartit(nom,D,o,n,arcs,pose){const L=new Map();for(let i=0;i<n;i++){const k=o+i*8,x=D[k],z=D[k+2],a=arcs.some(p=>Math.abs(p[0]-x)<.5&&Math.abs(p[1]-z)<.5),m=choix(nom,D[k+5],D[k+6],a,h(x,z,1));let l=L.get(m);if(!l)L.set(m,l=[]);l.push(...D.subarray(k,k+8))}
 for(const[m,l]of L)pose('porte_'+m,modele(m),new Float32Array(l),0,l.length/8)}
/** matière : bois peint ou verni, verre, fer, laiton, pierre ; à brancher après le traitement commun du mobilier */
export const PORTE=s=>{s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vPt;varying vec3 vPc;').replace('#include <color_vertex>',`vColor=vec4(1.);vPc=color;
#ifdef USE_INSTANCING_COLOR
vColor.rgb=instanceColor.rgb;
#endif
#ifdef USE_INSTANCING
vPt=vec3(position.x,position.y*length(instanceMatrix[1].xyz),position.z*length(instanceMatrix[2].xyz));
#endif`);
 s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vPt;varying vec3 vPc;float pRu=.5,pMe=0.,pV=0.;').replace('#include <color_fragment>',`#include <color_fragment>
{float dg=length(vGw-cameraPosition),pr=1.-smoothstep(10.,34.,dg);int mt=int(vPc.r*8.+.5);vec3 c=diffuseColor.rgb;float gris=dot(c,vec3(.25,.6,.15)),ha=h21(floor(vGw.xz*.8));
 float ver=smoothstep(.004,.05,c.r-c.b)*smoothstep(.55,.85,c.g/max(c.r,.001))*step(c.b,c.g);
 c=mix(vec3(gris),c,mix(.62,.86,ver));c=max(c,vec3(.016));
 vec2 q=vPt.zy;float lar=floor(q.x*7.+ha*9.);
 float ond=vn(vec2(q.x*9.+ha*40.,q.y*1.1))*.9,gr=fbm(vec2((q.x+ond*.035)*95.+lar*7.,q.y*3.2+ha*30.)),gf=vn(vec2(q.x*420.,q.y*14.));
 vec3 bv=c*mix(.55,1.55,gr)*mix(.88,1.1,gf);vec3 bp=c*(.93+.12*gr+.05*gf);
 vec3 bo=mix(bp,bv,ver*pr);
 // pied délavé et poussiéreux, coulures sous les traverses, peinture passée
 float pied=smoothstep(.55,.0,vPt.y+(vn(q*vec2(16.,3.))-.5)*.35),us=fbm(q*vec2(5.,2.3)+ha*20.);
 bo=mix(bo,vec3(dot(bo,vec3(.4)))*vec3(1.35,1.2,1.0)+.018,pied*.5);bo*=.84+.32*us;
 float ecl=smoothstep(.74,.80,vn(q*vec2(70.,24.)+ha*50.)*.55+us*.30+.30*smoothstep(.75,.0,vPt.y))*(1.-ver)*pr*step(.62,ha);bo=mix(bo,vec3(.20,.155,.11)*(.7+.6*gr),ecl*.45);
 pRu=mix(.60,.46,ver)+.22*gr*.6+pied*.18;
 if(mt==0)c=bo*vPc.g;
 else if(mt==1){vec3 d=normalize(vGw-cameraPosition);float re=vn(vec2(vGw.x-vGw.z,vGw.y)*vec2(1.7,1.1)-d.xz*3.+d.y*2.)*.6+vn(vec2(vGw.x+vGw.z,vGw.y*.7)*4.)*.25;c=mix(vec3(.035,.040,.044),vec3(.17,.185,.20),smoothstep(.25,.75,re))*(1.-.75*uNuit);pRu=.12;pV=1.;}
 else if(mt==2){c=vec3(.028,.030,.031)*vPc.g*(.8+.5*us)+vec3(.05,.02,.008)*smoothstep(.62,.8,us)*.6;pRu=.48;pMe=.35;}
 else if(mt==5){c=mix(c,vec3(gris),.25)*(.92+.12*us)*vPc.g;pRu=.38;pMe=.25;}
 else if(mt==3){c=vec3(.42,.27,.085)*(.55+.7*us);pRu=.34;pMe=.85;}
 else{float a=fbm(q*vec2(9.,30.));c=vec3(.46,.41,.33)*(.62+.6*a)*vPc.g;pRu=.82;}
 diffuseColor.rgb=c;}`).replace('#include <roughnessmap_fragment>','float roughnessFactor=pRu;').replace('#include <metalnessmap_fragment>','float metalnessFactor=pMe;').replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
{float hl=h21(floor(vGw.xz*.7)+7.);totalEmissiveRadiance+=vec3(1.,.66,.33)*pV*uNuit*step(.42,hl)*(.25+.45*smoothstep(0.,2.6,vPt.y));}`)};

/** chaînes d'angle et soubassements qui passeraient devant une porte : écrasés sur place (hauteur nulle) */
export function degage(D,ix){const B=ix.bloc;if(!B)return;const C=new Map(),cle=(x,z)=>Math.round(x/3)*4096+Math.round(z/3);for(const n of['porte_c','porte_s','porte_v'])if(ix[n])for(let i=0;i<ix[n][1];i++){const k=(ix[n][0]+i)*8,c=cle(D[k],D[k+2]);let l=C.get(c);if(!l)C.set(c,l=[]);l.push(k)}
 let m=0;for(let i=0;i<B[1];i++){const b=(B[0]+i)*8,x=D[b],z=D[b+2];for(let a=-1;a<2;a++)for(let e=-1;e<2;e++)for(const k of C.get(cle(x+a*3,z+e*3))??[]){const an=D[k+3],nx=Math.cos(an),nz=-Math.sin(an),dx=x-D[k],dz=z-D[k+2],d=dx*nx+dz*nz,t=Math.abs(-dx*nz+dz*nx);
  if(d>-.1&&d<.6&&Math.abs(Math.cos(D[b+3]-an))>.95&&t<D[k+5]/2+D[b+5]/2-.02&&D[b+1]<D[k+1]+D[k+6]-.03&&D[b+1]+D[b+6]>D[k+1]+.12&&D[b+6]>0){D[b+4]=D[b+5]=D[b+6]=0;m++}}}return m}
