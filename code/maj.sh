# secteur centre : scène, lettres, export, textures, dalles, volumes lointains
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8; P="venv/Scripts/python -W ignore"
$P src/scene.py vis > c1.log 2>&1 || { tail -5 c1.log; exit 1; }
$P src/lettres.py site/data | tail -1 & $P src/export.py mod/avignon.glb visite > c1e.log 2>&1 & wait; tail -1 c1e.log
mv mod/avignon_inst.* site/data/
$P src/textures_externes.py mod site/data | tail -2
$P src/dalles.py | cut -c1-200 & PYTHONPATH=loin $P src/relais.py | tail -1 & wait; echo FINI
