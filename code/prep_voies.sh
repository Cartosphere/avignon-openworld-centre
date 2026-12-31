# données d'un secteur : rasters, bâtiments, murs, terrain, toits, ombres (usage : prep_voies.sh sudest)
cd "$(dirname "$0")/$1"; export PYTHONIOENCODING=utf8; P="../venv/Scripts/python -W ignore"
$P src/rasters.py > r.log 2>&1 && $P src/build_geo.py > b.log 2>&1 || { tail -5 r.log b.log; exit 1; }
$P src/walls.py > w.log 2>&1 & $P src/terrain.py > te.log 2>&1 & ($P src/roofs.py > ro.log 2>&1; $P src/toits.py > to.log 2>&1) & wait
$P src/ombres.py > o.log 2>&1; $P src/aplanit.py > ap.log 2>&1; for f in r b w te ro to o ap; do echo "== $f"; tail -n 2 $f.log | cut -c1-300; done
