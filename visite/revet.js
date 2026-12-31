// Composition des sols : profil de chaque rue (chaussée, bords, filets de pierre, caniveau, bandes) lu dans data/profils.json et profil.png
import * as T from 'three';
export const PROFILS={a:{value:Array.from({length:16},()=>new T.Vector4())},b:{value:Array.from({length:16},()=>new T.Vector4())}};
export async function charge(u){const j=await fetch(u).then(r=>r.json());for(const [k,[,c,b,f,x,p,l]] of Object.entries(j.profils)){PROFILS.a.value[k].set(c,b,f,x);PROFILS.b.value[k].set(p,l,0,0)}}
export const PROFIL=`
uniform highp sampler2D uPF;uniform vec4 uPA[16],uPB[16];
// x : profil, y : distance signée à l'axe (m), z : distance au bord de chaussée (m, négative sur la chaussée)
vec3 profil(vec2 u){vec2 n=vec2(textureSize(uPF,0)),p=u*n-.5,f=fract(p);ivec2 i=ivec2(floor(p));vec3 a=texelFetch(uPF,i,0).rgb,b=texelFetch(uPF,i+ivec2(1,0),0).rgb,c=texelFetch(uPF,i+ivec2(0,1),0).rgb,d=texelFetch(uPF,i+ivec2(1,1),0).rgb;vec4 w=vec4((1.-f.x)*(1.-f.y),f.x*(1.-f.y),(1.-f.x)*f.y,f.x*f.y),t=vec4(a.r,b.r,c.r,d.r);
 vec4 s=vec4(dot(w,vec4(lessThan(abs(t-t.x),vec4(.02)))),dot(w,vec4(lessThan(abs(t-t.y),vec4(.02)))),dot(w,vec4(lessThan(abs(t-t.z),vec4(.02)))),dot(w,vec4(lessThan(abs(t-t.w),vec4(.02)))));float m=max(max(s.x,s.y),max(s.z,s.w)),id=s.x==m?t.x:s.y==m?t.y:s.z==m?t.z:t.w;
 vec4 v=w*step(.01,t);float q=max(dot(v,vec4(1.)),1e-4);return vec3(floor(id*25.5+.5),dot(v,vec4(a.g,b.g,c.g,d.g))/q*6.375-3.2,dot(v,vec4(a.b,b.b,c.b,d.b))/q*6.375-3.2);}
float bord(float x,float l){float w=max(fwidth(x),.004);return 1.-smoothstep(l-w,l+w,x);}
float couche(float ty){return ty<1.5?3.:ty<2.5?0.:ty<3.5?1.:ty<4.5?2.:ty<5.5?5.:ty<6.5?4.:ty<7.5?1.:ty<8.5?5.:3.;}
// filets, caniveau, bandes sombres, damier, plaques de fonte et reprises d'enrobé par-dessus la matière de base
void compose(inout vec3 t,inout vec2 nn,inout float ru,vec3 pf,vec2 rl,float ty,float pr){int k=int(pf.x);vec4 A=uPA[k],B=uPB[k];float e=pf.z,d=abs(pf.y);
 if(ty<1.5)t*=.62;
 if(ty>6.5&&ty<7.5){t*=vec3(1.17,1.06,.87);ru=.42;}
 if(ty>8.5){vec2 q=abs(fract(rl/2.7)-.5)*2.;float m=max(q.x,q.y),b=floor(m*4.+.35),n=mod(b,2.),j=vn(floor(rl/.3)*7.1);t=mix(vec3(.60,.56,.48),vec3(.075,.078,.082),n)*(.84+.3*j);ru=.5;vec2 g=abs(fract(rl/.3)-.5);t*=1.-.4*smoothstep(.46,.49,max(g.x,g.y))*pr;}
 if(e<-.25&&(ty<1.5||(ty>5.5&&ty<6.5))){
  vec2 c=vec2(14.,4.3),o=rl+vec2(3.,1.7),i=floor(o/c),f=(fract(o/c)-.5)*c;float a=h21(i+.5),b=h21(i+9.3),g=h21(i+21.7);vec2 s=vec2(.7+3.6*b*b,.28+.5*g);vec2 r=abs(f-vec2((b-.5)*4.,(g-.5)*2.))-s;float z=max(r.x,r.y);
  if(a<.42&&ty<1.5){float w=max(fwidth(z),.004),m=1.-smoothstep(-w,w,z);t*=mix(1.,a<.2?.70:1.26,m);t*=1.-.45*(1.-smoothstep(.0,.035+w,abs(z)))*pr;}
  c=vec2(9.5,3.1);i=floor(rl/c);f=(fract(rl/c)-.5)*c;a=h21(i+31.);b=h21(i+47.);g=h21(i+3.);if(a<.30){f-=(vec2(b,g)-.5)*vec2(6.,1.7);bool ro=b>.45;float x=ro?length(f)-.31:max(abs(f.x),abs(f.y))-.27,w=max(fwidth(x),.003),m=1.-smoothstep(-w,w,x);vec2 u=fract(f*15.)-.5;float mo=.7+.6*step(.0,u.x*u.y);t=mix(t,vec3(.085,.080,.074)*mix(1.,mo,pr)*(1.-.5*(1.-smoothstep(.0,.02+w,abs(x+.045)))*pr),m);nn*=1.-m;ru=mix(ru,.46,m);}
  t*=mix(1.,.80,smoothstep(-.55,-.12,e)*.7);}
 if(B.x>0.){float x=abs(mod(rl.x,B.x)-B.x*.5),m=bord(x,B.y*.5);t=mix(t,t*vec3(.20,.215,.245),m);}
 if(A.w>.5){float m=bord(d,.17);float j=1.-.45*(1.-smoothstep(.0,.012+fwidth(rl.x),abs(fract(rl.x/.62)-.5)*.62))*pr;t=mix(t,vec3(.50,.465,.40)*j*(.86+.26*vn(vec2(floor(rl.x/.62+.5)*3.7,1.)))*(1.-.35*bord(d,.04)),m);nn*=1.-m*.8;}
 if(A.z>0.){float m=bord(abs(e-A.z*.5),A.z*.5);float j=1.-.5*(1.-smoothstep(.0,.012+fwidth(rl.x),abs(fract(rl.x/.95)-.5)*.95))*pr;t=mix(t,vec3(.55,.515,.445)*j*(.84+.28*vn(vec2(floor(rl.x/.95+.5)*3.1,7.)))*(1.-.3*(1.-smoothstep(0.,.03,abs(e)))*pr),m);nn*=1.-m*.8;ru=mix(ru,.7,m);}}
`;
