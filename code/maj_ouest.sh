# secteur ouest (allées de l'Oulle, pont Daladier, Piot) : scène, export, enseignes, textures, dalles
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8; P="../venv/Scripts/python -W ignore"
cd ouest; $P src/scene.py vis > s1.log 2>&1 || { tail -5 s1.log; exit 1; }
$P src/lettres.py ../site/data/ouest ../data/enseignes.json | tail -1 & $P src/export.py ../mod/ouest/avignon.glb visite > s1e.log 2>&1 & wait; tail -1 s1e.log; cd ..; P="venv/Scripts/python -W ignore"
cp mod/ouest/avignon_inst.* site/data/ouest/; cp ouest/site/data/arbres.json site/data/ouest/
$P -c "from PIL import Image;a=Image.open('site/data/ouest/enseignes.png');a.resize((a.width//2,a.height//2),Image.LANCZOS).save('site/data/ouest/enseignes_l.png',optimize=True)"
$P src/textures_externes.py mod site/data ouest/ | tail -1; $P src/dalles.py site/data 3 | cut -c1-250; rm -f site/data/ouest/avignon.glb; echo FINI
