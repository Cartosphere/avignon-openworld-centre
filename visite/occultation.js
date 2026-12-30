// Occultation : la carte graphique teste une boîte par groupe d'objets contre la profondeur déjà dessinée.
// Un groupe caché deux fois de suite n'est plus dessiné ; il revient dès que sa boîte réapparaît.
import * as T from 'three';
export class Occultation{
 constructor(rd,sc){this.gl=rd.getContext();this.L=[];this.C=new Map();this.libres=[];this.actif=true;this.tour=0;this.n=0;this.G=new T.Group();this.G.name='occ';this.boite=new T.BoxGeometry(1,1,1);this.m=new T.MeshBasicMaterial({colorWrite:false,depthWrite:false,side:T.DoubleSide,transparent:true,fog:false});sc.add(this.G)}
 cadre(e){e.b.getCenter(e.p.position);e.b.getSize(e.p.scale);e.p.updateMatrix()}
 /** o : objet, b : boîte monde ; les objets de même clé partagent un seul test */
 ajoute(o,b,marge=.8,cle){b=b.clone().expandByScalar(marge);o.userData.base??=o.visible;const d=cle&&this.C.get(cle);if(d){d.os.push(o);d.b.union(b);this.cadre(d);o.visible=o.userData.base&&d.vu;return d}
  const e={os:[o],b,q:null,rate:0,vu:true,k:this.L.length,f:0,cle},p=e.p=new T.Mesh(this.boite,this.m),gl=this.gl;p.name='occ';p.matrixAutoUpdate=false;p.renderOrder=1e6;p.visible=false;this.cadre(e);
  p.onBeforeRender=()=>{e.f=this.tour;if(e.q||this.muet)return;e.q=this.libres.pop()??gl.createQuery();gl.beginQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE,e.q);e.ouvert=true};p.onAfterRender=()=>{if(e.ouvert){gl.endQuery(gl.ANY_SAMPLES_PASSED_CONSERVATIVE);e.ouvert=false}};this.G.add(p);this.L.push(e);if(cle)this.C.set(cle,e);return e}
 retire(e){const i=this.L.indexOf(e);if(i<0)return;this.L.splice(i,1);if(e.cle)this.C.delete(e.cle);e.p.removeFromParent();if(e.q){this.gl.deleteQuery(e.q);e.q=null}}
 pose(e,v){if(e.vu===v)return;e.vu=v;for(const o of e.os)o.visible=o.userData.base&&v}
 /** avant le rendu */
 suit(cam){const gl=this.gl,t=++this.tour;this.n=0;for(const e of this.L){if(e.q&&!e.ouvert&&(t+e.k)%2===0&&gl.getQueryParameter(e.q,gl.QUERY_RESULT_AVAILABLE)){const v=gl.getQueryParameter(e.q,gl.QUERY_RESULT);this.libres.push(e.q);e.q=null;if(v){e.rate=0;this.pose(e,true)}else if(++e.rate>1)this.pose(e,false)}
   if(!this.actif||e.b.distanceToPoint(cam.position)<1.5){this.pose(e,true);e.rate=0;e.p.visible=false}
   else{if(!e.vu&&t-e.f>9){this.pose(e,true);e.rate=0}e.p.visible=!e.q&&(t+e.k)%(e.vu?e.rate?2:9:3)===0}
   if(!e.vu)this.n+=e.os.length}}
 /** dessins annexes (miroir, reflets) : tout redevient visible le temps du rendu */
 sans(f){this.muet=true;const C=this.L.filter(e=>!e.vu);for(const e of C)for(const o of e.os)o.visible=o.userData.base;this.G.visible=false;try{f()}finally{for(const e of C)for(const o of e.os)o.visible=false;this.G.visible=true;this.muet=false}}
 /** le temps des ombres : ce que la caméra ne voit pas projette quand même */
 ombres(oui){for(const e of this.L)if(!e.vu)for(const o of e.os)o.visible=oui&&o.userData.base}
}
