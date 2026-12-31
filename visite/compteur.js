// Compteur de visites : l'Umami de Cartosphere. Sans cookie ni identifiant. Actif seulement sur le site public.
(()=>{
 if(location.hostname!=='cartosphere.github.io')return;
 const q=new URLSearchParams(location.search),de=q.get('de'); // provenance transmise par la page d'accueil, que sa redirection effacerait
 if(de){q.delete('de');const s=q.toString();history.replaceState(history.state,'',location.pathname+(s?'?'+s:'')+location.hash)}
 let page=false;window.compteurAvant=(type,p)=>{const u=new URL(p.url,location.href);for(const k of[...u.searchParams.keys()])if(!k.startsWith('utm_'))u.searchParams.delete(k);u.hash='';p.url=u.href;if(!page&&!p.name){page=true;if(de&&/^[\w.-]+$/.test(de))p.referrer='https://'+de+'/'}return p};
 const s=document.createElement('script');s.src='https://umami.cartosphere.app/script.js';s.async=true;Object.assign(s.dataset,{websiteId:'c5f35e54-d587-453d-9252-08a8854a470d',doNotTrack:'true',beforeSend:'compteurAvant'});document.head.append(s);
 const note=(n,d)=>{try{window.umami?.track(n,d)}catch{}},$=x=>document.querySelector(x);
 addEventListener('click',e=>{const b=e.target.closest?.('button');if(!b)return;
  if(b.closest('#p-lieux'))note('Lieu',{nom:(b.firstChild?.textContent??'').slice(0,60)});
  else if(b.id==='b-go')note('Balade');else if(b.id==='b-velo')note('Vélo');else if(b.id==='b-cred')note('Sources')},true);
 addEventListener('cartosphere:clin',()=>note('Clin d’œil Cartosphere'));
 const c=$('#charge'),o=new MutationObserver(()=>{if(!c.classList.contains('fini'))return;o.disconnect();note('Visite prête',{secondes:Math.round(performance.now()/1000),qualite:window.__a?.Q?.nom??'?'})});if(c)o.observe(c,{attributes:true,attributeFilter:['class']});
})();
