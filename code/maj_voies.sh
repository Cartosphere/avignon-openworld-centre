# secteurs le long de la voie ferrée : maj_voies.sh sudest|lyon|sudouest (scène, export, enseignes, textures, dalles)
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf8; P="../venv/Scripts/python -W ignore"; S=$1; case $S in sudest) N=4;; lyon) N=5;; sudouest) N=6;; ile) N=7;; villeneuve) N=8;; ligne) N=9;; esac
mkdir -p site/data/$S mod/$S; cd $S; $P src/scene.py vis > s1.log 2>&1 || { tail -5 s1.log; exit 1; }
$P src/lettres.py ../site/data/$S ../data/enseignes.json | tail -1 & $P src/export.py ../mod/$S/avignon.glb visite > s1e.log 2>&1 & wait; tail -1 s1e.log; cd ..; P="venv/Scripts/python -W ignore"
cp mod/$S/avignon_inst.* site/data/$S/; cp $S/site/data/arbres.json site/data/$S/
$P -c "from PIL import Image;a=Image.open('site/data/$S/enseignes.png');a.resize((a.width//2,a.height//2),Image.LANCZOS).save('site/data/$S/enseignes_l.png',optimize=True)"
$P src/textures_externes.py mod site/data $S/ | tail -1; [ -n "$2" ] || $P src/dalles.py site/data $N | cut -c1-250; [ -n "$2" ] || rm -f site/data/$S/avignon.glb; echo FINI $S
