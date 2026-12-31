"""Creuse les rues sous la voie ferrée dans le terrain d'un secteur (à lancer depuis gare/ ou est/, après sol.py). Sans effet si c'est déjà fait."""
import sys,os,pickle,shutil;sys.path.insert(0,'src');import passages_fer as PF
s=sys.argv[1];f='data/terrain.pkl';T=pickle.load(open(f,'rb'))
if T.get('passages') is None:
    if not os.path.exists('data/terrain_avant_passages.pkl'):shutil.copy(f,'data/terrain_avant_passages.pkl')
    pickle.dump(PF.creuse(T,s),open(f,'wb'))
else:print('terrain déjà creusé')
