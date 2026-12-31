# secteur gare : scène, export, enseignes, textures, dalles
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8; P="../venv/Scripts/python -W ignore"
cd gare; $P src/scene.py vis > c2.log 2>&1 || { tail -5 c2.log; exit 1; }
$P src/lettres.py ../site/data/gare ../data/enseignes.json | tail -1 & $P src/export.py ../mod/gare/avignon.glb visite > c2e.log 2>&1 & wait; tail -1 c2e.log; cd ..; P="venv/Scripts/python -W ignore"
cp mod/gare/avignon_inst.* site/data/gare/; cp gare/site/data/arbres.json site/data/gare/
$P src/textures_externes.py mod site/data gare/ | tail -1; $P src/dalles.py site/data 1 | cut -c1-250; echo FINI
