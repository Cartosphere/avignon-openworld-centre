# reconstruit et exporte un secteur : rebat.sh 1|2
# avant : src/rue.py puis src/revet.py centre|gare (sol) ; après : src/vie1.py, vie_essai.js dans la page, src/vie2.py (passants et voitures)
cd "$(dirname "$0")"
if [ "$1" = 2 ]; then cd gare; P=../venv/Scripts/python; O=../site/data/gare; else P=venv/Scripts/python; O=site/data; fi
[ "$2" = x ] || $P -W ignore src/scene.py vis 2>&1 | tail -2 | cut -c1-420
$P -W ignore src/export.py $O/avignon.glb visite | tail -1
# lettres des enseignes : le centre avant la gare, qui lit data/enseignes.json pour ne rien écrire en double
$P -W ignore src/lettres.py $O $([ "$1" = 2 ] && echo ../data/enseignes.json)
[ "$1" = 2 ] && cp site/data/{masque,pave}.png site/data/arbres.json $O/
true
