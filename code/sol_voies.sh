# passages creusés, rues, masque ; puis revêtements (usage : sol_voies.sh sudest lyon sudouest)
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8; P="../venv/Scripts/python -W ignore"
for k in $*; do (cd $k; [ -e data/terrain_avant_passages.pkl ] && cp data/terrain_avant_passages.pkl data/terrain.pkl; $P src/sol_passages.py $k > sp.log 2>&1; $P src/rue.py > ru.log 2>&1) & done; wait
for k in $*; do (cd $k; mkdir -p ../site/data/$k; $P src/solmasque.py $k > sm.log 2>&1 && cp site/data/*.png ../site/data/$k/; cd ..; venv/Scripts/python -W ignore src/revet.py $k > $k/re.log 2>&1; case $k in ile|villeneuve) venv/Scripts/python -W ignore voies/campagne.py $k >> $k/re.log 2>&1;; esac) & done; wait
for k in $*; do for f in sp ru sm re; do echo "== $k $f"; tail -n 4 $k/$f.log | cut -c1-260; done; done
