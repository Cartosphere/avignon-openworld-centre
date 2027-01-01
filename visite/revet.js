// Composition des sols : profil de chaque rue (chaussée, bords, filets de pierre, caniveau, bandes) lu dans data/profils.json et profil.png
import * as T from 'three';
export const PROFILS={a:{value:Array.from({length:20},()=>new T.Vector4())},b:{value:Array.from({length:20},()=>new T.Vector4())}};
export async function charge(u){const j=await fetch(u).then(r=>r.json());for(const [k,[,c,b,f,x,p,l]] of Object.entries(j.profils)){PROFILS.a.value[k].set(c,b,f,x);PROFILS.b.value[k].set(p,l,0,0)}}
export const PROFIL=`
uniform highp sampler2D uPF;uniform vec4 uPA[20],uPB[20];
// frontière lissée entre deux revêtements (pave.webp) : parmi les quatre cases voisines, celle dont la matière couvre ce point
/* jU : 1 là où la direction du raccord est franche, 0 où elle change ; jW : largeur d'un pixel au sol (m) */float jU=1.,jW=.01;
struct Lim{vec2 pa;float id;float d;float k;float s;};
Lim limite(vec2 u){ivec2 n=textureSize(uP,0);vec2 p=u*vec2(n)-.5,f=fract(p);ivec2 i=ivec2(floor(p)),m=n-1;vec3 a[4];vec2 j[4];float cr[4];vec4 w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y);
 for(int q=0;q<4;q++){ivec2 c=clamp(i+ivec2(q&1,q>>1),ivec2(0),m);vec3 z=texelFetch(uP,c,0).rgb*255.;float mt=floor((z.r+.5)/18.);a[q]=vec3(mt*30./255.,z.g/255.,texelFetch(uPF,c,0).r);if(a[q].z>.02)a[q].x=.5;float v=floor(z.b+.5),k=floor(v/64.);cr[q]=floor(z.r+.5-mt*18.);j[q]=vec2((v-k*64.)*.01,k);}
 float b=-9.,kk=0.;int o=0;for(int q=0;q<4;q++){float v=0.;vec4 t;for(int r=0;r<4;r++){t[r]=all(lessThan(abs(a[q]-a[r]),vec3(.01)))?j[r].x:-j[r].x;v+=w[r]*t[r];}if(v>b){b=v;o=q;}if(j[q].x<.4)kk=max(kk,j[q].y);}
 jU=(cr[0]==cr[1]&&cr[1]==cr[2]&&cr[2]==cr[3])?1.:0.;jW=dot(fwidth(u),vec2(n))*.25;
 float c=0.;if(kk>.5)for(int q=0;q<4;q++)if(c<.5&&j[q].y>.5)c=cr[q];if(c<.5)c=cr[o];for(int q=0;q<4;q++)if(c<.5)c=cr[q];return Lim(a[o].xy,a[o].z,max(b,0.),kk,c<.5?-1.:(c-1.)*.19635);}
// x : profil, y : distance signée à l'axe (m), z : distance au bord de chaussée (m, négative sur la chaussée)
vec3 profil(vec2 u,float id){vec2 n=vec2(textureSize(uPF,0)),p=u*n-.5,f=fract(p);ivec2 i=ivec2(floor(p));vec3 a=texelFetch(uPF,i,0).rgb,b=texelFetch(uPF,i+ivec2(1,0),0).rgb,c=texelFetch(uPF,i+ivec2(0,1),0).rgb,d=texelFetch(uPF,i+ivec2(1,1),0).rgb;vec4 w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y),t=vec4(a.r,b.r,c.r,d.r);
 vec4 v=w*step(.01,t);float q=max(dot(v,vec4(1.)),1e-4);return vec3(floor(id*25.5+.5),dot(v,vec4(a.g,b.g,c.g,d.g))/q*6.375-3.2,dot(v,vec4(a.b,b.b,c.b,d.b))/q*6.375-3.2);}
float bord(float x,float l){float w=max(fwidth(x),.004);return 1.-smoothstep(l-w,l+w,x);}
float couche(float ty){return ty<1.5?3.:ty<2.5?0.:ty<3.5?1.:ty<4.5?2.:ty<5.5?5.:ty<6.5?4.:ty<7.5?1.:ty<8.5?5.:3.;}
// filets, caniveau, bandes sombres, damier, plaques de fonte et reprises d'enrobé par-dessus la matière de base
void compose(inout vec3 t,inout vec2 nn,inout float ru,vec3 pf,vec2 rl,float ty,float pr,float lg){int k=int(pf.x);vec4 A=uPA[k],B=uPB[k];float e=pf.z,d=abs(pf.y);
 if(ty<1.5)t*=.62;
 /* trottoir des grandes voies : enrobé plus clair, fondu dans le sol au-delà de l'emprise connue */if(k==15)t*=mix(vec3(1.),vec3(1.78,1.64,1.42),smoothstep(0.,.05,e)*(1.-smoothstep(2.3,3.1,e)));
 if(ty>5.5&&ty<6.5){vec3 mo=pow(textureLod(uSC,vec3(.5,.5,4.),9.).rgb,vec3(2.2));t=mix(t,mo,.68)*(k>16?vec3(1.08,.98,.80):vec3(.86,.82,.74));float w=max(length(dFdx(rl)),length(dFdy(rl)));t*=1.+(vn(rl*74.)-.5)*.75*(1.-smoothstep(.004,.013,w));nn*=.35;}/* béton désactivé à gravier beige */
 if(k==16){t*=vec3(1.13,1.,.80)*(.86+.22*vn(rl*.55));ru=.62;}
 if(ty>6.5&&ty<7.5){t*=vec3(1.17,1.06,.87);ru=.42;}
 if(ty>8.5){vec2 q=abs(fract(rl/2.7)-.5)*2.;float m=max(q.x,q.y),b=floor(m*4.+.35),n=mod(b,2.),j=vn(floor(rl/.3)*7.1);t=mix(vec3(.60,.56,.48),vec3(.075,.078,.082),n)*(.84+.3*j);ru=.5;vec2 g=abs(fract(rl/.3)-.5);t*=1.-.4*smoothstep(.46,.49,max(g.x,g.y))*pr;}
 if(e<-.25&&(ty<1.5||(ty>5.5&&ty<6.5))){
  vec2 c=vec2(14.,4.3),o=rl+vec2(3.,1.7),i=floor(o/c),f=(fract(o/c)-.5)*c;float a=h21(i+.5),b=h21(i+9.3),g=h21(i+21.7);vec2 s=vec2(.7+3.6*b*b,.28+.5*g);vec2 r=abs(f-vec2((b-.5)*4.,(g-.5)*2.))-s;float z=max(r.x,r.y);
  if(a<.42&&ty<1.5){float w=max(fwidth(z),.004),m=1.-smoothstep(-w,w,z);t*=mix(1.,a<.2?.70:1.26,m);t*=1.-.45*(1.-smoothstep(.0,.035+w,abs(z)))*pr;}
  c=vec2(9.5,3.1);i=floor(rl/c);f=(fract(rl/c)-.5)*c;a=h21(i+31.);b=h21(i+47.);g=h21(i+3.);if(a<.30){f-=(vec2(b,g)-.5)*vec2(6.,1.7);bool ro=b>.45;float x=ro?length(f)-.31:max(abs(f.x),abs(f.y))-.27,w=max(fwidth(x),.003),m=1.-smoothstep(-w,w,x);vec2 u=fract(f*15.)-.5;float mo=.7+.6*step(.0,u.x*u.y);t=mix(t,vec3(.085,.080,.074)*mix(1.,mo,pr)*(1.-.5*(1.-smoothstep(.0,.02+w,abs(x+.045)))*pr),m);nn*=1.-m;ru=mix(ru,.46,m);}
  t*=mix(1.,.80,smoothstep(-.55,-.12,e)*.7);}
 if(B.x>0.){float x=abs(mod(rl.x,B.x)-B.x*.5),m=bord(x,B.y*.5);t=mix(t,t*vec3(.20,.215,.245),m);}
 if(k==17||k==18){if(e<-.3){/* deux rangs de dalles calcaires entre deux bandes d'enrobé sombre */float q=step(0.,pf.y)*3.3,lx=rl.x+q*.13,m=bord(d,.36);t*=1.-.30*bord(d,.66)*(1.-m);float j=1.-.5*(1.-smoothstep(0.,.010+fwidth(rl.x),abs(fract(lx/.9)-.5)*.9))*pr;t=mix(t,vec3(.60,.565,.49)*j*(.84+.28*vn(vec2(floor(lx/.9+.5)*3.7,q)))*(1.-.4*bord(d,.012)*pr),m);nn*=1.-m*.8;ru=mix(ru,.7,m);}}
 else if(A.w>.5){float m=bord(d,.17);float j=1.-.45*(1.-smoothstep(.0,.012+fwidth(rl.x),abs(fract(rl.x/.62)-.5)*.62))*pr;t=mix(t,vec3(.50,.465,.40)*j*(.86+.26*vn(vec2(floor(rl.x/.62+.5)*3.7,1.)))*(1.-.35*bord(d,.04)),m);nn*=1.-m*.8;}
 if(A.z>0.){float m=bord(abs(e-A.z*.5),A.z*.5);float j=1.-.5*(1.-smoothstep(.0,.012+jW,abs(fract(lg/.95)-.5)*.95))*pr*jU;t=mix(t,vec3(.55,.515,.445)*j*(.84+.28*vn(rl*vec2(1.1,0.)+7.))*(1.-.3*(1.-smoothstep(0.,.03,abs(e)))*pr),m);nn*=1.-m*.8;ru=mix(ru,.7,m);}}
// rang de pierre ou bordure posé sur la frontière ; la longueur des pierres suit la direction de la ligne, arrondie pour rester stable dans les courbes
void jointe(inout vec3 t,inout vec2 nn,inout float ru,Lim L,vec2 lo,float pr,float e,float ty){if(L.k<.5||(L.k<1.5&&e<.17&&(e>-.02||(ty<1.5&&e>-.45))))return;float l=L.k>1.5?.085:.10,m=bord(L.d,l);if(m<=0.&&L.d>l+.12)return;float an=max(L.s,0.),s=dot(lo,vec2(cos(an),sin(an))),pas=L.k>1.5?1.05:.80,x=abs(fract(s/pas)-.5)*pas;
 t*=1.-.42*(1.-smoothstep(l,l+.11,L.d))*(1.-m);
 vec3 c=(L.k>1.5?vec3(.57,.535,.465):vec3(.50,.47,.415))*(.82+.30*vn(lo*1.15))*(.92+.16*vn(lo*23.));c*=1.-.5*smoothstep(pas*.5-.010-jW,pas*.5-.002,x)*pr*jU;c*=1.-.45*smoothstep(l-.022,l,L.d)*pr;
 t=mix(t,c,m);nn*=1.-m*.85;ru=mix(ru,.72,m);}
`;
