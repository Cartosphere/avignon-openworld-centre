# secteur est : scène, export, enseignes, textures, dalles
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8; P="../venv/Scripts/python -W ignore"
cd est; $P src/scene.py vis > s1.log 2>&1 || { tail -5 s1.log; exit 1; }
$P src/lettres.py ../site/data/est ../data/enseignes.json | tail -1 & $P src/export.py ../mod/est/avignon.glb visite > s1e.log 2>&1 & wait; tail -1 s1e.log; cd ..; P="venv/Scripts/python -W ignore"
cp mod/est/avignon_inst.* site/data/est/; cp est/site/data/arbres.json site/data/est/
$P -c "from PIL import Image;a=Image.open('site/data/est/enseignes.png');a.resize((a.width//2,a.height//2),Image.LANCZOS).save('site/data/est/enseignes_l.png',optimize=True)"
$P src/textures_externes.py mod site/data est/ | tail -1; $P src/dalles.py site/data 2 | cut -c1-250; rm -f site/data/est/avignon.glb; echo FINI
