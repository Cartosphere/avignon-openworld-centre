"""Arbres de la visite, secteur est : liste replantée au bord des rues (arbres_voie.py), plus les arbustes des jardins de la rue des Teinturiers (teinturiers.JARDIN)."""
import json,sys,numpy as np
sys.path.insert(0,'est/src');import teinturiers as TE
CA,CB=.9997124573502831,.022875006495194558;A=json.load(open('est/site/data/arbres_replantes.json'));N=json.load(open('est/site/data/arbres.json'))
q=lambda w:np.array([CA*w[0]+CB*w[2]-734,CB*w[0]-CA*w[2]+350]);J=np.array([t[:2] for t in TE.JARDIN]);P=[w for w in N if np.hypot(*(J-q(w)).T).min()<.3];assert len(P)==len(J),(len(P),len(J))
C=json.load(open('est/data/massifs_carr.json'));pg=lambda q:[round(CA*(q[0]+734)+CB*(q[1]-350),2),round(q[2]-20,2),round(CB*(q[0]+734)-CA*(q[1]-350),2)]
P+=[pg(q)+q[3:] for q in C['arbres']]+[pg(q)+q[3:]+[.20] for q in C['arbustes']] # rue Carreterie ; sept valeurs : arbuste
json.dump(A+P,open('site/data/est/arbres.json','w'),separators=(',',':'));print('arbres',len(A),'+',len(P))
