"""Lance lampes_quai.py sous quatre hypothèses (retard du GPS en mètres ou en secondes, recalage serré ou souple) et ne garde que les mâts placés au même endroit à 2 m près. -> loin/lampes_quai.json"""
import json,os,subprocess,sys,numpy as np
H=[('_m',dict(RETARD='m')),('_s',dict(RETARD='s')),('_m_souple',dict(RETARD='m',SOUPLE='1')),('_s_souple',dict(RETARD='s',SOUPLE='1'))]
for p in [subprocess.Popen([sys.executable,'voies/lampes_quai.py'],env={**os.environ,**e},stdout=subprocess.DEVNULL) for _,e in H]:assert p.wait()==0
V=[{q['n']:q for q in json.load(open('loin/lampes_quai%s.json'%k))} for k,_ in H];O=[]
for n in V[0]:
    s=[v[n]['s'] for v in V]
    if np.ptp(s)<=2.:O.append(dict(n=n,s=float(np.median(s)),e=float(np.mean([v[n]['e'] for v in V])),etendue=float(np.ptp(s))))
json.dump(O,open('loin/lampes_quai.json','w'));print('retenus',[q['n'] for q in O])
