import sys;sys.argv=['x']
src=open('loin/acq.py').read().split("c=2000;")[0];exec(src)
from collections import Counter
for t in('construction_lineaire','construction_ponctuelle','troncon_de_voie_ferree'):
    k,o=wfs((t,(X-D,Y-D,X+D,Y+D)));json.dump(o,open(f'loin/{t}.json','w'));print(t,len(o),Counter(x['properties'].get('nature') for x in o).most_common(9))
for t in('construction_surfacique','zone_de_vegetation'):
    o=json.load(open(f'loin/{t}.json'));print(t,Counter(x['properties'].get('nature') for x in o).most_common(12))
