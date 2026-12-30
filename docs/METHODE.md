# Avignon en 3D, à hauteur de piéton

- `visite/` : la visite. Lancer `node demarrer.mjs` dans ce dossier, puis ouvrir http://127.0.0.1:8791/. Les fichiers sont statiques et peuvent être déposés tels quels sur un hébergement web.
  La touche E, ou le bouton « À vélo », fait monter à vélo : Z pour pédaler, S pour freiner, Q et D pour tourner, Maj pour accélérer, Espace pour sonner.
  Le bouton « Balade » propose un parcours en 8 étapes (1,7 km à vélo, puis 500 m à pied dans le jardin, où le vélo est interdit) et 10 détails à repérer. L'avancement reste dans le navigateur du visiteur, rien n'est envoyé.
- Deux cartes au format OpenWorld France (`openworld.json`, `openworld/carte.glb`, `openworld/apercu.jpg`) : le centre dans ce dépôt, la gare dans [avignon-openworld-gare](https://github.com/Cartosphere/avignon-openworld-gare).
  Les fichiers de la visite pèsent environ 200 Mo. En ligne, compressés par l'hébergeur, il faut environ 87 Mo pour démarrer, puis 44 Mo pour le jardin du Rocher des Doms (22 Mo sur téléphone).
- `code/` : scripts de fabrication (Python et Three.js). Ils attendent les données sources, qui ne sont pas incluses.

## Avant de proposer les cartes

1. Passer `autorisation_affichage` à `true` dans les deux `openworld.json`, une fois les conditions d'usage confirmées par OpenWorld France.
2. Proposer le totem d'Avignon sur FranceTotem : le lien `84-avignon` de la fiche suppose ce dossier, qui n'existe pas encore à notre connaissance.
3. Contrôler avec `node outils/verifier.mjs <dossier>` depuis le dépôt openworldfrance.

| Carte | Triangles | Poids | Emprise |
|---|---|---|---|
| Centre | 495 435 | 14,9 Mo | 764 m de côté |
| Gare | 490 533 | 14,8 Mo | 940 m de côté |

Limites du format : 500 000 triangles et 15 Mo.

## Ce qui est relevé, ce qui ne l'est pas

Le panneau « Sources » de la visite le détaille. En bref : volumes et hauteurs viennent du LiDAR HD de l'IGN ; 911 façades sont redessinées d'après les photos Panoramax d'octobre 2024 ; 3 581 façades sans photo exploitable suivent des règles d'architecture par rue et par époque.

Hôtel de ville, Opéra, Halles, Petit Palais, Hôtel des Monnaies, cathédrale et basilique Saint-Pierre sont modelés d'après le LiDAR, la BD TOPO et des photos de référence ; leurs ornements sont interprétés. Les escaliers suivent OpenStreetMap et les hauteurs du LiDAR.

### Remparts, tour des Anges, musée lapidaire

- Remparts (`code/src/remparts.py`) : tracé de la BD TOPO recalé sur le LiDAR HD, chemin de ronde, parapets, merlons et tours aux hauteurs relevées mètre par mètre. Là où les arbres cachent le mur, la hauteur voisine est prolongée. Mâchicoulis à arcs côté Rhône, rang de corbeaux côté gare, d'après des photos Panoramax ; le rythme des créneaux est interprété.
- Tour des Anges (`code/src/anges.py`), à l'est du palais : corps, étage en retrait et toit aux cotes du LiDAR ; arcs et fenêtres d'après des photos de Wikimedia Commons, consultées et non reproduites.
- Musée lapidaire (`code/gare/src/lapidaire.py`), rue de la République : volumes du LiDAR, façade redessinée d'après des photos Panoramax et, pour l'étage, Wikimedia Commons. Sculptures simplifiées, inscription de la frise omise, côtés et arrière sans leurs fenêtres.
- Escalier d'entrée du palais (`code/src/sol.py`) : 22 marches et mur redessinés sur le relevé 3D.

### Saint-Martial, square Perdiguier, cité administrative, Corps-Saints

- Temple Saint-Martial et office de tourisme (`code/gare/src/stmartial.py`) : clocher, contreforts et façades redessinés aux hauteurs du LiDAR.
- Square Agricol-Perdiguier (`code/gare/src/perdiguier.py`) : jardin en contrebas, bassins, arcs du cloître, pelouse, bancs, monuments, buvette et grilles, placés d'après OpenStreetMap et le LiDAR. Plantes simplifiées.
- Bustes, statues et inscriptions du square (`code/gare/src/statuaire.py`, `bustes.py`, `sculpte.py`) : sculptés par calcul d'après des photos Fotoshi de @jlzimmermann (CC BY 4.0), consultées et non reproduites. Ressemblance approchée ; trois statues antiques ne suivent que leur description OpenStreetMap, et un pagne a été ajouté à deux statues.
- Cité administrative (`code/gare/src/cite.py`) : façades, combles, pavillon de l'horloge, grille et portail.
- Place des Corps-Saints (`code/gare/src/corpssaints.py`) : façade et portails des Célestins, chapelle, fontaine aux Cygnes et douze terrasses. Emprises et noms viennent d'OpenStreetMap et peuvent dater ; nombre de tables, couleurs et type de mobilier sont interprétés. Façades de la place éclaircies d'après photos.
- Outils communs : `code/gare/src/zones.py` (sols, grilles, plantations) et `code/gare/src/ordre.py` (ordres d'architecture).

### Arbres, esplanade de la cité, soir sur les terrasses

- Arbres (`visite/platanes.js`) : les platanes et les arbres moyens ont un vrai branchage, généré dans la page à partir de la position, de la hauteur et du houppier relevés par le LiDAR.
- Esplanade de la cité administrative (`code/gare/src/cite.py`) : pavés étroits, douze arbres en bacs de bois, bancs, mâts en équerre, abribus et fontaine, placés sur l'orthophoto IGN et OpenStreetMap. Hauteurs des arbres et des bassins estimées.
- Place des Corps-Saints : guirlandes, bougies, vaisselle et ardoises sont interprétées ; les fosses des platanes suivent des photos.
- Lumière indirecte recalculée pour le secteur de la gare (`code/src/lumiere.py`, puis `code/src/lumiere_pack.py`).

### Sol, place du Palais et abords

- Sol : `code/src/sol.py` ajoute des arêtes franches au modèle de terrain, là où il arrondissait marches et murs. Place du Palais en trois dalles séparées par des marches, mur de l'entrée du palais (rampe d'un côté, marches de l'autre), murs du Rocher des Doms. Chaque dalle est plane et garde la légère pente mesurée par le LiDAR (1,6 à 3,7 %).
- Cathédrale : volumes des toits d'après le LiDAR (`cathedrale.py`). Fontaine et Calvaire : place et taille d'après les photos, sculptures simplifiées (`parvis.py`).
- Rue Peyrolerie : bandes de rocher au pied du palais et arc au-dessus de la rue (`roche.py`). Le tracé suit les façades ; le relief de la roche, la hauteur sous l'arc et les lanternes sont interprétés.
- Entrée du Palais des Papes (`champeaux.py`) : le bas de la façade est redessiné, car le relevé 3D y avait fondu visiteurs et panneaux dans le mur. Emplacements et dimensions des niches et des baies viennent du relevé, les formes de photos Panoramax (2017 et 2024). Sculptures simplifiées, panneaux d'exposition omis, voûte du passage extrapolée.
- Passage vers le cinéma Utopia : traversée couverte, rue du Vice-Légat, grille de la Mirande (`passage.py`). L'intérieur du passage est extrapolé.
- Extrapolés aussi : milieu de l'Opéra côté rue Corneille, flancs de l'hôtel de ville, face sud des Halles, garde-corps du belvédère du Rocher, plantes des parterres de la mairie.
- Photos de référence : Panoramax, Licence Ouverte 2.0 et CC BY-SA 4.0. Aucune façade photo n'est collée ; seuls de petits échantillons de matière viennent des photos en Licence Ouverte.

### Revêtements des rues

`code/src/revet.py` donne à chaque rue un profil parmi 14 : enrobé et trottoirs clairs, ruelle bordée de pierre, caniveau central, pavés entre trottoirs de dalles, dalles blondes à bandes sombres, etc. Les sources sont prises dans cet ordre :

1. Photos Panoramax : 301 vues lues rue par rue, soit 137 rues et environ 53 % du linéaire. Une rue qui change de revêtement a plusieurs profils.
2. Étiquettes OpenStreetMap (`surface`, `highway`), puis type de voie, pour le reste.
3. Orthophoto IGN : contrôle de la clarté et de la teinte par profil dans le secteur du centre. Elle ne tranche pas entre deux revêtements, car les rues étroites y sont à l'ombre.

Le résultat est une image par secteur (`visite/data/profil.png` : profil, distance à l'axe, distance au bord), dessinée à l'affichage par `visite/revet.js`. 31 vues ont été comparées à leur photo. Les largeurs, les joints, les reprises d'enrobé et les regards sont interprétés. Les cartes OpenWorld France gardent l'ancien sol.

### Voitures et passants

- Silhouettes (`code/src/passants.py` -> `visite/data/passants.bin`) : six modèles imaginaires, aucune personne réelle, en deux niveaux de détail. Visages, cheveux et tissus sont colorés dans la page (`visite/vie.js`).
- Passants : 850 trajets calculés sur les trottoirs, places et rues piétonnes de la maquette, hors talus, pelouses et massifs (`code/src/vie1.py`, `vie2.py`). Affluence selon l'heure, moindre sous la pluie et la neige. Clients assis sur les chaises des terrasses.
- Voitures : 49 itinéraires selon les sens de circulation d'OpenStreetMap, 547 places tirées des parkings et du stationnement cartographiés. Elles freinent devant le visiteur, les passants, le tram et les autres voitures.
- Personnages, véhicules, trajets et densité sont inventés. Aucune marque, aucun comptage réel. Les feux tricolores ne sont pas simulés.
- Deux cases du panneau « Lumière » les masquent. Les cartes OpenWorld France n'en ont pas.

### Carrousel de la place de l'Horloge

- Emplacement : contour OpenStreetMap (way 234587008). Toiture : cône ajusté sur le LiDAR HD, 5,2 m de rayon, sommet à environ 7 m du sol.
- Formes et couleurs : photos Panoramax de 2017 et 2024 (CC BY-SA 4.0), consultées et non reproduites. Douze travées, deux étages, chevaux blancs, nacelles à ailes et dauphins, nacelles à parasol, escalier rouge, caisse « La Belle Époque ».
- Fabrication : panneaux en relief (`code/src/carrousel.py`), chevaux sculptés (`code/src/carrousel_cheval.py`), réunis par `code/src/carrousel_pack.py`. La structure, l'éclairage et la rotation sont dans `visite/carrousel.js`.
- Il tourne 78 secondes, s'arrête 20 secondes et s'illumine la nuit. Le visiteur, le vélo et les passants le contournent : 9 trajets sur 845 déviés par `code/src/carrousel_trajets.py`, à relancer après `vie2.py`.
- Interprété : paysages peints, nombre et place des chevaux et des nacelles, vitesse. Absent : grilles de fermeture et barrière. Les cartes OpenWorld France n'ont pas le carrousel.

### Parvis de la gare et tramway

- Plan du parvis (`code/gare/src/esplanade.py`) : orthophoto actuelle de l'IGN. Voies, quais et arbres : OpenStreetMap. Altitudes : LiDAR HD. Formes du mobilier, des abris et des pavillons : photos Panoramax de 2024 à 2026.
- Rame : trois caisses, 24 m sur 2,40 m, sans logo ni publicité. Détails de carrosserie interprétés.
- Dans la visite, une rame par sens circule et marque l'arrêt « Gare Centre » 22 secondes (`visite/tram.js`). Elle freine si le visiteur est sur la voie. L'horaire est inventé. Dans la carte OpenWorld France, une rame est fixe, à quai.
- Extrapolés : position de chaque plante, intérieur des pavillons à vélos, poteaux de caténaire et alignements d'arbres le long du boulevard, éclairage de nuit.

Les matières viennent d'échantillons de photos Panoramax (voir « Lumière et matières »).

## Lumière et matières

- Matières : `code/src/preleve.py` redresse des échantillons de pierre, d'enduit et de dalle pris sur 18 photos Panoramax (octobre 2024, SOGEFI, Licence Ouverte 2.0). `code/src/matieres.py` en tire des textures répétables de 2 048 pixels, posées pierre par pierre. Joints, pavés et calades sont recomposés ; enrobé (`enrobe.py`), béton et stabilisé sont dessinés.
- Lumière indirecte : `code/src/lumiere.py` calcule la part de ciel visible et le rebond du soleil sur une grille de 4 m, à six heures de la journée ; `lumiere_pack.py` les assemble pour la visite (fichiers `lum_*.bin`). À relancer si les bâtiments changent.
- Vitres : elles reflètent la rue autour du visiteur. Les pièces et rayonnages derrière sont inventés.
- Gouttières, descentes d'eau, salissures et coulures sont extrapolées.
- Les cartes OpenWorld France reçoivent les nouvelles matières, mais ni la lumière calculée, ni les reflets, ni les gouttières : l'éclairage dépend du site.

### Le temps qu'il fait

Panneau « Lumière » de la visite : clair, mistral, brume, pluie, neige. Tout est calculé à l'affichage par `visite/meteo.js`, aucun relevé météo n'est utilisé.

- Pluie : la chaussée mouillée reflète l'image déjà affichée ; hors champ, elle reprend la rue filmée autour du visiteur. Les flaques sont placées au hasard, pas relevées.
- Neige : elle se pose sur ce qui regarde le ciel, sauf à l'abri. Le scan du jardin des Doms est alors remplacé par le jardin modélisé, un scan ne pouvant pas blanchir.
- Lien direct vers une ambiance : `visite/?temps=pluie&heure=21.8#République`.
- Les cartes OpenWorld France n'ont pas ces effets.

## Jardin du Rocher des Doms

Dans la visite, le jardin s'affiche avec le relevé 3DGS de l'auteur (24 avril 2026, 3,6 millions de splats, environ 6 100 m²) dès que l'on marche le long du parcours scanné. Ailleurs dans le jardin, et en vue d'ensemble, on voit la maquette modelée. Le sol de marche et le contour du bassin viennent du maillage du même relevé ; l'eau du bassin, absente du relevé, est ajoutée. Les franges bleues du ciel au bord des feuilles sont corrigées.

Un second relevé (24 avril 2026, 10 h 24) couvre la partie nord et le belvédère. Seules les données brutes et un nuage de points sans couleur existent : il faut calculer le modèle 3DGS dans LCC Studio et l'exporter en PLY avant de pouvoir l'intégrer. Il est déjà calé en Lambert 93.

Le format OpenWorld France n'accepte pas les splats. Dans la carte, le jardin est donc modelé : couleurs du sol, contour du bassin et forme des houppiers tirés du relevé ; kiosque, statue, margelle et barrière redessinés à leurs dimensions.

La ville au-delà des deux secteurs vient de la BD TOPO et de la BD ORTHO : volumes simples, floue de près.

## Jardins du Palais des Papes

À l'est du palais, `code/src/verger.py` modèle le Jardin du Palais et le Jardin du Pape (terrasse à 26-27 m) et le Verger Urbain V (en contrebas, 23,5 m). Niveaux, murs, pergolas et grands arbres viennent du LiDAR et de l'orthophoto. Plantations et mobilier suivent les photos du ministère de la Culture et de Panoramax ; leur détail est interprété. L'escalier entre les deux niveaux vient d'une photo de 2017 et reste à vérifier sur place.

## Enseignes

La visite affiche 737 enseignes de commerce (344 au centre, 393 à la gare ; une boutique peut en avoir plusieurs), avec 539 plaques de rue et 5 croix de pharmacie. Noms, activités et positions viennent d'OpenStreetMap (ODbL), extrait du 28 décembre 2026. Quand OpenStreetMap ne donne pas de nom, l'enseigne indique le métier. `code/src/enseignes.py` choisit la façade, `code/src/lettres.py` dessine les lettres.

- Aucun logo : les noms sont écrits dans des caractères neutres.
- Extrapolé : couleurs, caractères, largeur des devantures, enseignes en drapeau (environ un commerce sur quatre), emplacement exact des plaques.
- Contrôle : sur 17 enseignes lisibles sur les photos Panoramax d'octobre 2024, 14 portent le même nom. Écarts : Club Med, Bijou Brigitte et Family 3.0, à vérifier sur place.
- Non placés dans le secteur modelé, faute de façade sûre : 17 commerces au centre et 13 à la gare.

### Rue de la République

`code/gare/src/devantures.py` (même fichier dans `code/src/`) décrit 35 façades, baie par baie : vitrines, portes, rideaux, arcs, stores, bandeaux, lettres, balcons et type d'intérieur.

- Dimensions lues sur les photos Panoramax redressées d'octobre 2024. Commerces et couleurs mis à jour avec OpenStreetMap (27 décembre 2026) et les photos Fotoshi de @jlzimmermann (CC BY 4.0), consultées une par une et non reproduites.
- Estimé : une partie des baies de Rituals et de L'Occitane, cachées par les arbres. Affiches abstraites, intérieurs inventés selon l'activité (`visite/lumiere.js`).
- Les murs présents dans les deux secteurs ne sont plus dessinés deux fois quand l'autre secteur les détaille (`data/doublons.json`).

## Contrôle des murs

`code/src/trous.py` lance des rayons depuis la rue et depuis le ciel, et compte ceux qui voient l'envers d'une surface, donc un mur ou un toit manquant. Il accepte aussi une carte exportée en second argument. Le vérificateur d'OpenWorld France ne fait pas ce contrôle. Au centre, les points restants touchent surtout des dos de murets et de reliefs ; les six plus gros amas ont été regardés à l'écran, sans trou visible.

| | Points de rue voyant un défaut |
|---|---|
| Visite, centre | 3,2 % |
| Visite, gare | 0,7 % |
| Carte centre | 2,3 % |
| Carte gare | 0,4 % |

## Droits sur les relevés

Les reliefs du Palais des Papes, la rue Banasterie et le Rocher des Doms s'appuient sur les relevés 3D de l'auteur. Les relevés sont sous licence CC BY-NC 4.0 ; les formes simplifiées fondues dans les cartes suivent l'ODbL.
