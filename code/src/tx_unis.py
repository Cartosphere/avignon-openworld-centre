"""Textures identiques d'un quartier à l'autre : data/tx_unis.json renvoie chaque copie vers un seul fichier.
À relancer si des textures changent (ref/livre.py le fait avant chaque livraison)."""
import glob,hashlib,json,collections,os,sys
S=sys.argv[1] if len(sys.argv)>1 else 'site';G=collections.defaultdict(list)
for p in sorted(glob.glob(S+'/data/tx_l/*.jpg')+glob.glob(S+'/data/*/tx_l/*.jpg')):
    if os.path.exists(p.replace('tx_l','tx')):G[hashlib.md5(open(p,'rb').read()).hexdigest()].append(p.replace('\\','/').split('/data/')[1].replace('tx_l/','tx/'))
U={q:v[0] for v in G.values() if len(v)>1 for q in v}
json.dump(U,open(S+'/data/tx_unis.json','w'),separators=(',',':'));print('textures partagées',len(U),'->',len(set(U.values())))
