# Avignon en 3D, à hauteur de piéton

- `visite/` : la visite. Lancer `node demarrer.mjs` dans ce dossier, puis ouvrir http://127.0.0.1:8791/. Les fichiers sont statiques et peuvent être déposés tels quels sur un hébergement web.
  La touche E, ou le bouton « À vélo », fait monter à vélo : Z pour pédaler, S pour freiner, Q et D pour tourner, Maj pour accélérer, Espace pour sonner.
  La touche R, ou le bouton « En voiture », donne une voiture dans la rue ouverte la plus proche : Z pour accélérer, S pour freiner ou reculer, Q et D pour tourner, Maj pour rouler plus vite, Espace pour klaxonner, E pour descendre. On roule librement, sans parcours imposé.
  Le bouton « Balade » propose un parcours en 8 étapes (1,7 km à vélo, puis 500 m à pied dans le jardin, où le vélo est interdit) et 10 détails à repérer. L'avancement reste dans le navigateur du visiteur, il n'est pas envoyé.
- Deux cartes au format OpenWorld France (`openworld.json`, `openworld/carte.glb`, `openworld/apercu.jpg`) : le centre dans ce dépôt, la gare dans [avignon-openworld-gare](https://github.com/Cartosphere/avignon-openworld-gare).
  La visite se télécharge au fil de la marche. Mesuré place de l'Horloge, une fois les alentours chargés : 46 Mo sur téléphone, 104 Mo sur ordinateur. Le jardin du Rocher des Doms, la Villa Créative et les autres quartiers s'ajoutent quand on s'en approche.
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

Le panneau « Sources » de la visite le détaille. En bref : volumes et hauteurs viennent du LiDAR HD de l'IGN ; 911 façades sont redessinées d'après les photos Panoramax d'octobre 2024 ; 3 581 façades sans photo exploitable suivent des règles d'architecture par rue et par époque. S'y ajoutent environ 3 100 façades du quartier des Teinturiers et de l'université : 63 sont redessinées d'après photo le long de la rue des Teinturiers et 122 le long de la rue Carreterie (plus 7 côté quartier de la Ligne), les autres suivent des règles.

Hôtel de ville, Opéra, Halles, Petit Palais, Hôtel des Monnaies, cathédrale et basilique Saint-Pierre sont modelés d'après le LiDAR, la BD TOPO et des photos de référence ; leurs ornements sont interprétés. Les escaliers suivent OpenStreetMap et les hauteurs du LiDAR.

### Remparts, tour des Anges, musée lapidaire

- Remparts (`code/src/remparts.py`) : tracé de la BD TOPO recalé sur le LiDAR HD, chemin de ronde, parapets, merlons et tours aux hauteurs relevées mètre par mètre. Là où les arbres cachent le mur, la hauteur voisine est prolongée. Mâchicoulis à arcs côté Rhône, rang de corbeaux côté gare, d'après des photos Panoramax ; le rythme des créneaux est interprété.
- Tour des Anges (`code/src/anges.py`), à l'est du palais : corps, étage en retrait et toit aux cotes du LiDAR ; arcs et fenêtres d'après des photos de Wikimedia Commons, consultées et non reproduites.
- Musée lapidaire (`code/gare/src/lapidaire.py`), rue de la République : volumes du LiDAR, façade redessinée d'après des photos Panoramax et, pour l'étage, Wikimedia Commons. Sculptures simplifiées, inscription de la frise omise, côtés et arrière sans leurs fenêtres.
- Escalier d'entrée du palais (`code/src/sol.py`) : 22 marches et mur redessinés sur le relevé 3D.

### Portes et poternes

`code/src/portes_ville.py`, commun aux secteurs centre, gare, est et sud-ouest : les murs sont réellement percés, et chaque passage se traverse à pied.

- Porte du Rocher (`code/src/roc_porte.py`) : un seul volume de roche, du pied du rempart à la falaise, où sont creusés deux tunnels, un par sens de circulation, sur les axes d'OpenStreetMap. Le LiDAR ne voit que le dessus du rocher : la chaussée de la voie est a été creusée dans le terrain, au niveau relevé à ses deux bouts. Forme des voûtes et relief de la roche estimés d'après photos.
- Porte du Rhône, Porte Saint-Michel, Porte Saint-Lazare (tour et avant-cour), poternes Banasterie, Pompidou, Monclar et des Teinturiers ; baies des deux tours de la porte de la République.
- Porte Saint-Roch (`roch()`) : grande arche brisée côté boulevard, voûte en plein cintre plus haute côté rue, bornes à l'entrée. Poterne Raspail. Toutes deux dans le secteur sud-ouest.
- Relevé : emplacement (OpenStreetMap, LiDAR HD), hauteur des murs et des tours. Estimé d'après des photos Panoramax : largeur et hauteur des passages, moulures. Le relief des rochers est interprété, les plaques sont composées en lettrage neutre.
- Terrain : `code/src/sol_portes.py` creuse la voie du Rocher et aplanit le parvis de Saint-Agricol ; à relancer après `sol.py`. Reconstruction du secteur de la gare : `code/maj_gare.sh`.
- Poterne de l'Oratoire (`code/ouest/src/portes_ville.py`) : poterne du rempart et porche de la place, reliés à pied. Aspect d'après une photo libre de Wikimedia Commons, consultée et non reproduite. Coupe du porche estimée.
- Porte de la Ligne, porte Saint-Joseph et poterne Saint-Lazare : voir « Quartier de la Ligne ».
- Non faites : vannes de la poterne des Teinturiers.

## Quartier de la Ligne

Un carré détaillé de 784 m de côté au nord-est du centre, entre la rue Banasterie, le Rhône et le boulevard Saint-Lazare (`code/ligne/src`). 559 façades, toutes dessinées par règles.

- Porte de la Ligne (`porte_ligne.py`) : plan de la BD TOPO, hauteurs du LiDAR HD. Bossages, claveaux, pilastres et corniches d'après des photos libres de Wikimedia Commons et de Panoramax, consultées et non reproduites. Intérieur du passage et petite porte latérale : estimés.
- Porte Saint-Joseph et poterne Saint-Lazare : murs percés, passages traversables. Largeur et hauteur estimées d'après photos.
- Remparts : hauteurs du LiDAR HD ; courtines avec ou sans mâchicoulis selon les photos.
- Quai (`code/src/quai_ligne.py`, partagé avec le centre) : 420 m de mur entre le boulevard et le quai bas, tracé et niveaux relevés dans le LiDAR HD (`code/voies/lignes_quai.py`), ainsi que l'emplacement des deux escaliers doubles. Nombre de marches, garde-corps et parements : estimés d'après photos.
- Souterrain du boulevard du Quai Saint-Lazare (`passages_fer.py`) : rampes et niveaux relevés dans le LiDAR HD. Sous la dalle, invisible pour le LiDAR, la hauteur libre et le niveau de la chaussée sont estimés.
- Lampadaires du quai (`code/voies/lampes_ortho.py`) : treize mâts à crosse, pied lu sur l'orthophoto de l'IGN (départ de l'ombre), à quelques décimètres près. Cette lecture remplace le premier calcul, tiré des seules photos à 360° (`lampes_quai.py`, `lampes_choix.py`) : il plaçait sept mâts avec des erreurs allant jusqu'à 3 m. Hauteur (8,3 m) et dessin estimés d'après les photos, consultées et non reproduites.
- Bateaux amarrés (`code/src/bateaux.py`) : quinze coques, dont un hôtel-restaurant de 78 m, quatre péniches d'habitation de 26 à 39 m, neuf vedettes et une vedette de secours. Position, longueur et largeur lues sur l'orthophoto ; hauteurs tirées du LiDAR HD quand le bateau y figure ; aspect d'après les photos Panoramax d'août 2025. Orthophoto, LiDAR et photos ne datent pas du même jour : certains bateaux ont pu partir. Aménagements de pont (plantes, tables, transats, panneaux solaires de détail) supposés. Coques sans nom ni marque. Les bateaux amarrés ne se visitent pas.
- Bac du Rocher des Doms (`code/src/bateaux.py`, `visite/quai.js`) : bateau de 12,9 × 4,5 m et ses deux embarcadères. Ligne d'après OpenStreetMap, dimensions et pontons d'après l'orthophoto, aspect d'après des photos libres de Wikimedia Commons, consultées et non reproduites. Une boucle dure 5 min 28 s, arrêts compris : cadence, manœuvres et aménagement intérieur supposés, sans rapport avec les horaires réels. On monte et on descend quand il est à quai (touche E ou bouton).
- Feux et panneaux (`code/src/signaux_quai.py`, `code/voies/cameras_quai.py`) : un gabarit de hauteur, deux potences de direction, feux des deux portes, arrêt de bus « Aubanel », limitation à 50, baignade interdite, sens interdit et zone de rencontre. Positions par relèvement sur les photos à 360°, recalées sur les treize lampadaires (écart latéral médian 0,17 m) : 1 à 2 m près. Les deux potences et le feu du quai sont recoupés avec l'orthophoto ou le LiDAR. Textes lus sur les photos, lettrage neutre, sans logo. Îlots piétons lus sur l'orthophoto. La durée des feux est supposée.
- Essais non retenus : panneaux repérés automatiquement par Panoramax (position à 1 ou 2 m près, sans recalage), détection des mâts dans le LiDAR (elle confond mâts, descentes d'eau et angles de façade), objets de Mapillary (clé d'accès et logo exigés, réutilisation dans une maquette publiée non précisée).
- Non fait : circulation propre au quartier. Les feux changent, mais aucune voiture ne roule sur ce boulevard.
- Reconstruction : `code/sol_voies.sh ligne`, puis `code/maj_voies.sh ligne`. Le bac se refait par `python src/bateaux.py site/data`.

## Mobilier et reprises de détail

- `visite/mobilier.js` : conteneurs, lanternes, lampadaires, bancs, corbeilles, bornes, arceaux, chaises, tables et coffrets redessinés en détail. Mêmes emplacements qu'avant. Formes génériques, sans marque ; ce ne sont pas des relevés. Sur téléphone, chaises et tables restent simples.
- Haut de la rue de la Vieille Juiverie (`code/src/juiverie.py`) : un mur de soutènement et une rampe remplacent un talus qui n'existait pas. Tracé et altitudes lus sur les points LiDAR HD : rue à 30,4 m, rampe de 30,7 à 33,9 m, parapet de 1,05 m. Revêtement de la rampe supposé.
- Cathédrale : le portail sous le grand arc est dégagé ; un volume de remplissage le masquait. Le point de vue du parvis n'est plus dans le calvaire.
- Rue des Teinturiers : les bancs de pierre sont posés entre les platanes et la chaussée, comme sur les photos ; l'emplacement exact de chacun reste supposé.

## Conduite, feux et stops

- `visite/auto.js` : habitacle et conduite. `visite/data/auto.json` (2 860 rues, 279 km, par `code/voies/auto.py`) porte les sens uniques et les vitesses d'OpenStreetMap.
- `visite/carrefours.js` : feux, stops et cédez-le-passage. `visite/data/signaux.json` vient de `code/voies/acq_feux.py`, puis de `code/voies/signaux_osm.py` : 126 feux, 48 stops, 62 cédez-le-passage, 31 carrefours réglés, plus les deux portes du quai de la Ligne.
- Emplacements et sens : OpenStreetMap. Supposés : la durée des feux (36 s de vert sur l'axe principal, 20 s sur l'axe secondaire, 3 s d'orange, 2 s de rouge général), le côté exact des poteaux, les lignes au sol, la largeur des rues.
- Les voitures de la circulation s'arrêtent au rouge et au stop, et cèdent le passage. Chaque conducteur a son tempérament : temps de réaction, distance, accélération, courtoisie. Un sur deux environ laisse passer le piéton qui attend au bord, avec un appel de phares ; bloqués, ils klaxonnent.
- Les passants regardent les voitures, attendent au bord, pressent le pas quand il en vient une, contournent les obstacles et le visiteur, et s'arrêtent parfois. Ils ne suivent pas les feux piétons. Tout est dans `visite/vie.js` (fonctions `sentir`, `libre`, `roule`).
- `visite/sons.js` synthétise moteur, portière et klaxons. Une case « Sons » les coupe dans les réglages.
- La voiture freine seule devant un véhicule ou un passant. Elle circule dans les rues ouvertes aux voitures et, au pas (10 km/h), dans les rues et places piétonnes. Sa vitesse suit la limite de la rue ; Maj permet de la dépasser de 60 %.
- Zones piétonnes : OpenStreetMap isole des bouts de rue ouverts aux voitures, comme la rue de la Vieille Juiverie, qui débouche sur la place du Palais, piétonne. Sans ces zones, la voiture y restait enfermée. `code/voies/pietonnes.py` ajoute 11 km de rues et 4,7 ha de places piétonnes (à relancer après `couloir.py`). C'est un choix de jeu, pas la réglementation : en vrai, ces rues restent interdites à la circulation ordinaire.
- Axes recalés : certains axes d'OpenStreetMap longent un mur ou un rebord dans la maquette (rue de la Vieille Juiverie, par exemple). `code/voies/releve_couloir.js` relève tous les 2 m les positions où la voiture tient, puis `code/voies/couloir.py` recale l'axe : 134 rues sur 1 549. Un tronçon de la rue de la Banasterie, qui passait dans un contrefort, est recalé à la main (`MAIN` dans le même script). Les ponts gardent leur axe.
- Lignes de voies : `visite/marquage.js`, données `visite/data/marquage.json` calculées par `code/voies/marquage.py`. 1 703 traits sur les axes dont OpenStreetMap donne le nombre de voies ou la bande cyclable. Rythme réglementaire (3 m peints, 10 m de vide entre voies ; 3 m et 1,33 m le long des bandes cyclables). La position exacte des lignes n'est pas relevée : elle se déduit de l'axe et d'une largeur de voie supposée.
- La voiture ne se gare que là où ses roues sont à plat et où elle peut avancer de 5 m, sans borne ni voiture garée. Si elle reste coincée 3 s alors qu'on accélère, elle est remise dans la rue.
- Essai de toutes les rues : `code/voies/essai_rues.js`.
- Essai : `code/voies/essai_auto.js` conduit la voiture seule d'un point à un autre.

## Passages sous la voie ferrée

`code/src/passages_fer.py`, commun à cinq secteurs. 18 ouvrages, tous traversables à pied ou à vélo :

- secteurs gare et est : avenue Monclar, avenue Saint-Ruf (avec le tram), tunnel du Blanchissage, avenue de Saint-Jean (deux ouvrages), avenue Ferdinand Bec ;
- secteur sud-est : avenues de l'Arrousaire, des Sources, de la Trillade (deux ouvrages) et Pierre-Semard (deux ouvrages), route de Montfavet ;
- secteur route de Lyon : avenues de la Folie et du Cimetière, traverse du Chemin de fer, route de Lyon ;
- secteur sud-ouest : avenue Eisenhower.

- Relevés : tracé des rues et des voies (OpenStreetMap), niveaux de la rue et des voies (LiDAR HD), bords des ouvrages (orthophoto IGN).
- Estimés d'après des photos Panoramax, consultées et non reproduites : murs, poutres, colonnes de l'avenue Monclar, arche de l'avenue Ferdinand Bec, garde-corps. Aucune photo utilisable n'a été trouvée pour le tunnel du Blanchissage ni pour l'avenue de Saint-Jean : leur aspect est supposé.
- Hauteur libre sous les tabliers : estimée, d'après les photos et les limites affichées. Les limites affichées dans la rue sont plus basses, par exemple 2,65 m avenue Saint-Ruf.
- Sous le pont de l'avenue Saint-Ruf, la caténaire descend de 1,75 m et le pantographe du tram se replie d'autant. Éclairage de nuit : 40 luminaires, disposition supposée.
- Le terrain est creusé par `code/src/sol_passages.py`, à relancer après `sol.py`. Aux sorties de Monclar et du Blanchissage, le sol est prolongé de quelques dizaines de mètres hors du secteur (`bandes` ; le relief lointain de `code/loin/build.py` y est évidé).

### Cinq églises

`code/src/eglises.py` : Saint-Didier, Saint-Agricol et son parvis, l'Oratoire, Saint-Symphorien-les-Carmes et Saint-Charles.

- Relevé : volumes, faîtages, clochers et niveaux du parvis (LiDAR HD, BD TOPO).
- D'après des photos Panoramax et Wikimedia Commons, consultées et non reproduites : portails, rosaces, baies, contreforts. Les proportions fines et les statues sont simplifiées.
- Les faces cachées depuis la rue sont déduites. Les intérieurs ne sont pas modélisés.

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

`code/src/revet.py` donne à chaque rue un profil parmi 15 : enrobé et trottoirs clairs, ruelle bordée de pierre, caniveau central, pavés entre trottoirs de dalles, dalles blondes à bandes sombres, etc. Les sources sont prises dans cet ordre :

1. Photos Panoramax : 301 vues lues rue par rue, soit 137 rues et environ 53 % du linéaire. Une rue qui change de revêtement a plusieurs profils.
2. Étiquettes OpenStreetMap (`surface`, `highway`), puis type de voie, pour le reste.
3. Orthophoto IGN : contrôle de la clarté et de la teinte par profil dans le secteur du centre. Elle ne tranche pas entre deux revêtements, car les rues étroites y sont à l'ombre.

Le résultat est une image par secteur (`visite/data/profil.png` : profil, distance à l'axe, distance au bord), dessinée à l'affichage par `visite/revet.js`. 31 vues ont été comparées à leur photo. Les largeurs, les joints, les reprises d'enrobé et les regards sont interprétés.

Raccords entre deux sols : `code/src/joints.py` lisse les frontières de ces images, fond les éclats de moins de 7 m² dans leur voisinage et calcule la distance à chaque frontière (rangée avec le revêtement dans `visite/data/pave.webp`, une image par secteur ; ce fichier remplace `pave.png` et `joint.webp`). L'affichage y pose un rang de pierre entre deux revêtements, ou une bordure contre la terre et l'herbe. Le tracé suit les données ; le rang de pierre et la bordure sont un choix de dessin, pas un relevé. Hors du centre, la chaussée en enrobé des voies publiques a une bordure et un trottoir plus clair (profil 15) : contour de la chaussée issu des données, teinte du trottoir et dessin de la bordure choisis. `joints.py` passe en dernier, après `revet.py` et les scripts qui retouchent `pave.png`.

Mains courantes des escaliers : posées seulement sur la partie en pente, car OpenStreetMap prolonge l'escalier jusqu'à l'axe de la rue et la rampe barrait la chaussée (`code/src/escaliers.py`). Feuillages : `code/src/arbres_voie.py` relève le bas du feuillage au-dessus des chaussées et des trottoirs, resserre les arbustes et replante au bord du trottoir les troncs tombés dans une chaussée ; 10 arbres sans place libre sont retirés. À relancer après chaque export. Les positions d'`arbres.json` sont celles de la page : repère de la ville entière, tourné de 1,3° par rapport au Lambert-93, sans décalage de secteur.

 Les cartes OpenWorld France gardent l'ancien sol.

### Éclairage des rues et boulevards

- Aucun relevé public des lampadaires d'Avignon : OpenStreetMap en compte 345 sur la zone et data.gouv.fr n'a pas de jeu de données. Les 1 260 mâts ajoutés (`code/src/lampes_voies.py` -> `visite/data/lampes.json`, `visite/lampes.js`) sont donc **extrapolés** : ni leur position, ni leur modèle, ni leur hauteur (8,2 m sur les boulevards, 5,6 m ailleurs) ne sont relevés.
- Règle : au bord du trottoir, tous les 28 m environ, en quinconce sur les voies larges, à au moins 19 m de toute lumière déjà posée, hors troncs, bâtiments et chaussées. Mâts du parc relais de l'île Piot : supposés aussi.
- La carte de lumière nocturne couvre maintenant toute la zone visitable, rive nord comprise.
- Ordre : `parkings_photo.py` et `lampes_voies.py`, mesure du sol dans la visite, puis `vie_parcs.py`, qui écarte ce qui tombe sur un toit, un pont ou un relief.

### Voitures et passants

- Silhouettes (`code/src/passants.py` -> `visite/data/passants.bin`) : six modèles imaginaires, aucune personne réelle, en deux niveaux de détail. Visages, cheveux et tissus sont colorés dans la page (`visite/vie.js`).
- Parkings (`code/src/parkings_photo.py`, `code/src/vie_parcs.py`) : 1 022 voitures relevées sur l'orthophoto de l'IGN (20 cm), dont 751 au parc relais de l'île Piot. Ce sont les places occupées le jour de la prise de vue. Détection automatique, puis tri à l'œil : quelques erreurs possibles. Sous les arbres et dans l'ombre, les rangées sont complétées par règle. Modèles et couleurs inventés. 47 voitures garées trop près de l'axe d'une rue ont été retirées. Au loin, la page affiche une carrosserie allégée.
- Passants : 850 trajets calculés sur les trottoirs, places et rues piétonnes de la maquette, hors talus, pelouses et massifs (`code/src/vie1.py`, `vie2.py`). Affluence selon l'heure, moindre sous la pluie et la neige. Clients assis sur les chaises des terrasses.
- Voitures : 49 itinéraires selon les sens de circulation d'OpenStreetMap, 547 places tirées des parkings et du stationnement cartographiés. Elles freinent devant le visiteur, les passants, le tram et les autres voitures.
- Personnages, véhicules, trajets et densité sont inventés. Aucune marque, aucun comptage réel ; les signes des plaques sont illisibles.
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
- Lumière indirecte : `code/src/lumiere.py` calcule la part de ciel visible et le rebond du soleil sur une grille de 4 m, à six heures de la journée, pour un soleil de mi-octobre (réglage `DECL` en tête du script) ; `lumiere_pack.py` les assemble pour la visite (fichiers `lum_*.bin`). À relancer si les bâtiments changent.
- Vitres : elles reflètent la rue autour du visiteur. Les pièces et rayonnages derrière sont inventés.
- Gouttières, descentes d'eau, salissures et coulures sont extrapolées.
- Les cartes OpenWorld France reçoivent les nouvelles matières, mais ni la lumière calculée, ni les reflets, ni les gouttières : l'éclairage dépend du site.

### Rendu réel : une couche commune à toute la ville

`visite/reel.js` s'applique à tous les matériaux d'un coup, puis à l'image finale.

- Murs et sols : variations de teinte à l'échelle du mètre, grain, petits creux, coulures, crasse dans les recoins peu éclairés, traces et taches au sol. Ces marques sont placées au hasard, pas relevées. Le détail fin s'efface au loin et s'arrête plus tôt sur téléphone.
- Image finale : réponse d'un capteur photo, pour qu'un mur en plein soleil blanchisse et que l'ombre reste lisible.
- Hors téléphone : ombres de contact au pied des objets et rebond coloré dans les recoins clairs.
- Réglage : `code/src/ref_photos.py` compare la maquette à six photos Panoramax de la rue Carreterie (octobre 2024, SOGEFI, Licence Ouverte 2.0), aux mêmes points de vue, avec un soleil d'octobre. Hautes lumières des façades (échelle de 0 à 1) : photos 0,96 à 0,98 ; maquette 0,79 à 0,87 avant, 0,89 à 0,97 après. Contraste fin des façades : photos 0,056 à 0,067 ; maquette 0,050 à 0,059 avant, 0,059 à 0,068 après.
- Ombres portées : les deux faces de chaque mur comptent (ajout signalé dans `visite/js/three.module.js`), sinon la lumière fuit sur les moulures des façades à contre-jour.
- Soleil : celui de la mi-octobre, date des photos de référence, quelle que soit la date de la visite. Lever vers 8 h 20, coucher vers 19 h 05, 37° au plus haut. La visite s'ouvre à 16 h. Les arbres gardent leurs feuilles d'été.
- Reste différent des photos : câbles, volets ouverts et voitures garées manquent en partie.
- Les cartes OpenWorld France n'ont pas cette couche.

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

La ville au-delà des sept secteurs vient de la BD TOPO et de la BD ORTHO : volumes simples, floue de près.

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

## Qualité d'image et téléchargement

- Trois niveaux, choisis selon l'appareil et modifiables dans « Réglages » : léger (téléphone), standard, ultra. La visite baisse d'elle-même la définition si l'image ralentit.
- Standard et ultra ont une version téléphone (`TEL` dans `visite/qualite.js`), choisie dès que l'écran est tactile : textures, ombres et rayon chargé réduits, sans anticrénelage matériel. Mémoire graphique estimée sur un même trajet de cinq lieux, écran de téléphone simulé sur PC : ultra 4,1 Go avant, environ 1,5 Go après (1,7 Go en pointe). Ce n'est pas une mesure sur un vrai téléphone.
- Si l'appareil manque de mémoire, la visite redémarre un palier plus bas, au même endroit, et le dit à l'écran. Si la page a été fermée de force en standard ou en ultra, l'ouverture suivante descend aussi d'un palier.
- Les textures identiques d'un quartier à l'autre ne sont chargées qu'une fois (`visite/data/tx_unis.json`, fabriqué par `code/src/tx_unis.py` : 132 fichiers renvoyés vers 14).
- `?diag` dans l'adresse affiche un relevé : puce graphique, palier, définition, images par seconde. Rien n'est envoyé.
- La ville détaillée est découpée en 627 dalles (48 Mo en tout) d'environ 100 m (`code/src/dalles.py`, `visite/dalles.js`). Seules les dalles proches sont chargées, et on attend au bord d'une dalle qui n'est pas encore arrivée. Au loin, des volumes simples tirés de la BD TOPO les remplacent (`code/src/relais.py`).
- L'eau du Rhône est recoupée sur la grille des dalles, pour qu'aucun trou n'apparaisse dans le fleuve pendant le chargement.
- Le grain des matières (`hg()` dans `visite/main.js`) reste régulier loin du centre ; l'ancienne fonction dessinait des rayures sur l'herbe des talus.
- Ce qui est derrière la caméra ou caché par les immeubles n'est pas dessiné (`visite/occultation.js`).
- Première ouverture : les matières (une cinquantaine de programmes graphiques) se préparent toutes en même temps au lieu d'une par une, et la page ne se fige plus. Mesuré en local sur un PC : 17,6 secondes avant, 8,3 après. Cela tient à deux des quatre courts ajouts signés « Cartosphere » dans `visite/js/three.module.js`, à reporter si three.js est mis à jour, et à `matieres()` dans `visite/main.js`.
- Mode Photo (touche P) : l'image fixe s'affine pendant quelques secondes, puis s'enregistre.
- `code/maj.sh` refabrique le secteur centre, `code/maj_est.sh` le quartier des Teinturiers et de l'université, `code/maj_ouest.sh` les allées de l'Oulle, `code/maj_voies.sh sudest|lyon|sudouest|ile|villeneuve|ligne` les trois quartiers le long des voies, les deux carrés de l'île et le quartier de la Ligne.

### Moteur WebGPU (essai)

`?moteur=webgpu` dans l'adresse fait dessiner la visite par WebGPU au lieu de WebGL. Sans ce paramètre, rien ne change. Ajouter `&diag` pour lire le moteur actif, les images par seconde et le temps par image.

- `visite/webgpu.js` : même scène three.js, mêmes effets. `visite/glsl2wgsl.js` traduit les nuanceurs GLSL de la visite en WGSL ; `visite/gpu_tri.js` contient le tri fait par la carte graphique ; `visite/gpu_effets.js` contient la pluie, la neige, le sol mouillé, les nuages de points et le mode photo.
- Les objets immobiles sont réunis par matière et découpés en paquets de 128 triangles. À chaque image, la carte graphique écarte elle-même ce qui est hors champ, de dos, trop loin ou caché, puis dessine. Passants, véhicules et vitres restent dessinés un par un.
- Anticrénelage 4× (`&msaa=1` pour le couper). Les reflets des vitrines sont refaits une face par image au lieu de six d'un coup.
- Les points des scans 3D sont triés par la carte graphique (tri par base sur 16 bits de profondeur) au lieu du processeur.
- Mémoire : WebGL ne reçoit presque plus rien. Les grandes textures ne sont chargées en pleine définition que lorsque la carte signale qu'elles se voient ; celles qui ne servent plus depuis 15 secondes sont allégées au-delà de 420 Mo sur téléphone, 1,5 Go sur ordinateur.
- Mesures sur ordinateur (RTX 2080 Super), format téléphone, six vues (pluie, nuit, scans des Doms et de la Villa Créative, Rhône), en temps par image :

| Qualité | Définition | WebGL | WebGPU |
|---|---|---|---|
| Ultra | 1000×1950 | 6,8 à 9,6 ms | 4,6 à 6,7 ms |
| Légère | 600×1170 | 6,1 à 8,3 ms | 3,4 à 4,2 ms |

- Mémoire graphique estimée, sur le même parcours :

| Qualité | Moment | WebGL | WebGPU |
|---|---|---|---|
| Ultra | ouverture | 0,6 Go | 0,7 Go |
| Ultra | après six lieux | 1,3 Go | 2,0 Go, 1,8 Go après une pause |
| Légère | ouverture | 0,4 Go | 0,6 Go |
| Légère | après six lieux | 0,8 Go | 1,3 Go |

- Sur un téléphone à puce Adreno 840, qualité légère, rue de la République (version précédente du moteur) : 60 images par seconde avec les deux moteurs ; temps de processeur de 6,0 ms par image en WebGPU, 13,0 ms en WebGL.
- Sur le même téléphone, version du 2 janvier 2027 avant la correction ci-dessous : qualité ultra à 50 images par seconde sous la pluie (université : 8,1 ms de processeur et 17,8 ms de carte graphique par image ; rue de la République : 6,8 et 17,3 ms) ; qualité légère à 60 images par seconde (5,6 et 11,6 ms).
- Tri par la carte graphique : fait deux fois par image, d'abord contre la profondeur de l'image précédente, puis contre celle de l'image en cours. Sans le second passage, ce qui se découvre en marchant manque pendant une image. La profondeur réduite se lit à partir de la pleine définition : avec des tailles impaires, une lecture proportionnelle tombe une case à côté et fait disparaître des objets visibles.
- Intérieurs : le sol n'est mouillé que là où le ciel est visible (volume de lumière précalculé) et jamais dans les pièces de la liste `PIECES` de `visite/lumiere.js`. Les menuiseries et grandes vitres des intérieurs (`hall_mobilier`, `hall_mobilier_objet`) arrêtent le promeneur, dans les deux moteurs.
- Lumières de nuit (`visite/gpu_lampes.js`, WebGPU seulement) : chaque lampadaire, lanterne, vitrine, guirlande et phare proche éclaire murs, sol et passants. La carte graphique range les lumières par carreaux de 4 m autour du visiteur et garde les plus fortes de chaque carreau ; plus loin, l'ancienne carte d'éclairage prend le relais.
- Ombres de nuit : chaque lampadaire proche a sa carte d'ombre, calculée une fois puis rafraîchie quand le décor change (une ou deux par image). Passants et véhicules ont la leur, refaite à chaque image, sous les lampadaires les plus proches (un à quatre selon la qualité). Phares et vitrines éclairent sans ombre portée. La puissance des lampes est réglée à l'œil, pas mesurée sur place.
- Sous 20 textures par matière (minimum de la norme : 16), le sol ne peut pas être dessiné : la visite reste alors en WebGL.
- Limites : WebGPU occupe encore plus de mémoire que WebGL, car la géométrie des quartiers chargés reste sur la carte. Si WebGPU est absent, la visite s'ouvre en WebGL ; s'il est perdu en route, la page se recharge en WebGL.
- `&garde` (essais seulement) garde les deux moteurs en vie pour comparer leurs images.
- `code/voies/essai_webgpu.js` : banc de comparaison des deux moteurs.

## Mesure d'audience

`visite/compteur.js` compte les visites avec l'Umami de Cartosphere, sans cookie. Il ne s'active que sur `cartosphere.github.io` : une copie locale ou déposée ailleurs n'envoie rien. Il note aussi le temps de chargement, les lieux choisis dans la liste, la balade, le vélo, les sources et la surprise trouvée.

## Rue de la Banasterie

`code/src/banasterie.py` : chapelle des Pénitents Noirs de la Miséricorde et mur de l'ancienne prison Sainte-Anne. Les volumes viennent du relevé 3D de l'auteur et du LiDAR HD, car la BD TOPO ignore le mur et simplifie trop l'emprise de la chapelle. Le grand relief de la façade est une interprétation, pas une copie.

## Répertoire des lieux

Le menu « Lieux » donne accès à 1 479 lieux nommés dans OpenStreetMap, en plus des lieux à voir en premier (`visite/data/lieux.json`). Il comprend une recherche, les lieux les plus proches et douze rubriques. Les noms des façades proches s'affichent en marchant.

- `code/src/lieux_osm.py` relève les objets nommés dans les trois secteurs ; `code/src/lieux.py` les classe et calcule un point d'arrivée dégagé devant chaque façade. Résultat : `visite/data/poi.json` (93 ko, chargé après l'ouverture).
- Lien direct vers un lieu : ajouter son nom à l'adresse, par exemple `#Musée Angladon`.
- Un lieu a pu fermer ou changer de nom depuis la dernière mise à jour d'OpenStreetMap. Six établissements n'ont pas de point d'arrivée dégagé et n'apparaissent pas.

## Rue des Teinturiers, université, Villa Créative

Troisième secteur de la visite, à l'est (`code/est/src`, fichiers dans `visite/data/est/`). Les cartes OpenWorld France ne le contiennent pas.

- Rue des Teinturiers (`teinturiers.py`) : canal creusé dans le terrain, parapets de moellons à dalles usées, passerelles, pompe, portail des Pénitents Gris. Tracé, largeurs et niveau de l'eau viennent du LiDAR HD, les formes de photos Panoramax consultées et non reproduites. Les quatre roues tournent dans la page (`visite/roues.js`) ; vitesse et détails interprétés.
- Université, ancien hôpital Sainte-Marthe : façade et parvis (`univ.py`), hall (`hallu.py`), grand escalier (`escal.py`). Dimensions calculées à partir de neuf photos 360° de l'auteur (1er septembre 2022), à quelques décimètres près. Textes, tableaux et statues sont évoqués, non reproduits.
- Université, bâtiment sud (`sud.py`) : la façade nord suit les photos 360° ; les autres reprennent la même composition. L'intérieur s'arrête au vestibule. Emprise et hauteurs : BD TOPO et LiDAR HD.
- Sols du campus : `code/src/hall_sol.py` pose les dalles, l'allée et les pelouses. À relancer après `revet.py` et après `maj_est.sh`.
- Villa Créative (`code/src/villa3dgs.py`) : relevé 3DGS de l'auteur, environ 7 000 m². 2,95 millions de splats sur ordinateur (37 Mo), 0,83 million sur téléphone (10 Mo), chargés à l'approche. Ciel pris dans les arbres effacé, véhicules garés floutés.
- Sol de la rue des Teinturiers (`code/src/pave_teint.py`, puis `joints.py est`) : petits pavés bruns d'un mur à l'autre, sans trottoir, traversée de la rue Guillaume-Puy comprise, lus sur les photos Panoramax du 17 octobre 2024.
- Rive des jardins (`rive_teint.py`) : deux passerelles fermées par des grilles de fer, portail à pilastres, mur gris, mur de béton et son appentis, clôtures. Positions tirées des photos recalées, à environ 1 m près ; hauteurs recoupées au LiDAR HD quand il les voit. Supposé : les arbustes derrière les grilles (six, essences et tailles devinées) et le détail des ferronneries.
- Patine (`patine_teint.py`) : câbles, coffrets, soubassements de ciment, herbes au pied des platanes et des murets. Leur présence est réelle, leur tracé est inventé. Les griffonnages sont des traits sans texte : aucun tag réel n'est recopié.
- Platanes : plusieurs troncs étaient étêtés ou morts sur les photos d'octobre 2024. La maquette garde les arbres entiers relevés par le LiDAR.
- Façades de la rue des Teinturiers (`facades_teint.py`) : 63 murs décrits un par un, sur les deux rives, de la rue de la Bonneterie au rempart. Étages, baies, volets, balcons, portes, devantures et enseignes sont lus sur 220 photos Panoramax (SOGEFI, 17 octobre 2024, Licence Ouverte 2.0), recalées puis redressées sur les murs de la BD TOPO à 25-40 cm près. Les photos ne sont pas reproduites. Les noms sont recoupés avec OpenStreetMap et écrits en lettres neutres.
  - Supposé : les étages cachés par les platanes ou hors du cadre (surtout au n° 73 et aux immeubles voisins, à l'est de la rue Guillaume-Puy, et rive sud derrière les arbres) prolongent les travées visibles. L'échafaudage présent le jour de la photo n'est pas repris.
  - Deux enseignes illisibles restent sans nom. Les commerces sont ceux d'octobre 2024 et ont pu changer.
- Façades de la rue Carreterie (`facades_carr.py`) : 129 murs décrits un par un, du Portail Matheron à la porte Saint-Lazare. Même méthode et mêmes sources que la rue des Teinturiers (Panoramax, SOGEFI, octobre 2024, Licence Ouverte 2.0). Les photos ne sont pas reproduites ; les enseignes sont en lettres neutres, sans logo. Les noms de personnes sont omis.
- Monuments de la rue Carreterie (`carreterie.py`) : clocher des Augustins (base carrée, étage octogonal, pyramide ajourée, campanile de fer), halle ouverte de la place des Carmes, portail gothique du n° 23. Hauteurs et plans viennent du LiDAR HD et de la BD TOPO, le dessin des photos. Ornements simplifiés.
- Sol de la rue Carreterie (`code/src/pave_carr.py`, après `pave_teint.py`, puis `joints.py est`) : enrobé à caniveau central en dalles calcaires, plateaux en béton beige aux carrefours, trottoirs en calade à l'ouest. Limites entre tronçons à environ 2 m près.
- Mobilier de la rue Carreterie : massifs d'arbustes, ganivelles, boules de pierre, conteneurs enterrés et terrasses, lus sur les photos à 1 ou 2 m près. Essences et nombre exact de tables supposés. L'immeuble en travaux en 2024 est dessiné sans échafaudage, façade supposée.
- Autres façades du quartier : environ 3 000, dessinées par règles d'architecture. Enseignes et plaques de rue d'après OpenStreetMap.
- Passants : 152 trajets (`code/src/vie_est.py`, à relancer après `vie2.py`). Pas de voitures en circulation dans ce secteur.

## Allées de l'Oulle, pont Daladier, île Piot

Quatrième secteur de la visite, à l'ouest (`code/ouest/src`, fichiers dans `visite/data/ouest/`). Les cartes OpenWorld France ne le contiennent pas.

- Pont Édouard-Daladier (`oulle.py`) : axe, profil en long, arches, pile en rivière et largeur du tablier mesurés dans le LiDAR HD, 326 m modelés, rampes comprises. On passe dessus et dessous. Garde-corps et lampadaires supposés.
- Bateaux à quai : huit coques placées et dimensionnées d'après le LiDAR et l'orthophoto ; modèles génériques, sans nom. L'eau et les bateaux ne se visitent pas.
- Esplanade : 19 160 m² de stabilisé clair lus sur l'orthophoto (`code/src/oulle_sol.py`, à relancer après `revet.py`). L'orthophoto peut dater d'avant les derniers travaux de la promenade. La grande roue temporaire n'est pas représentée.
- Parkings (`parkings.py`) : rangées relevées sur l'orthophoto, 546 voitures garées. Leur modèle et leur couleur sont inventés.
- Berges : 742 arbustes tirés du LiDAR, en plus des arbres.
- Circulation (`code/src/vie_ouest.py`, à relancer après `vie_est.py`) : 16 itinéraires, dont 9 sur le pont, et piétons sur les trottoirs du pont.
- L'angle sud-est, commun avec le secteur de la gare, est dessiné par ce dernier.
- Pas encore fait : poterne de l'Oratoire, façades du secteur lues sur photos.

## Le long des voies : sud-est, route de Lyon, sud-ouest

Trois secteurs de 784 m de côté, collés aux précédents (`code/sudest/src`, `code/lyon/src`, `code/sudouest/src`). Les cartes OpenWorld France ne les contiennent pas.

- Volumes et sols : LiDAR HD, BD TOPO et BD ORTHO de l'IGN ; rues, enseignes et plaques : OpenStreetMap.
- 6 348 façades dessinées par règles d'architecture, aucune lue sur photo. Le quartier est donc plausible, pas fidèle dans le détail.
- Passants : 284 trajets. Voitures : 64 itinéraires et 1 400 places occupées (`code/src/vie_voies.py`), inventés à partir du tracé des rues. Chaque trajet porte son origine dans `vie.bin`.
- Raccords : `code/src/revet.py` lit les rues des secteurs voisins, `code/voies/couture.py` reporte la bande commune dans les secteurs déjà faits.
- Sur le parking au sud des allées de l'Oulle, un arbre classé « sol » dans le LiDAR formait un cône de terre de 6 m : corrigé par `code/voies/arbre_sol.py`.
- Ordre de fabrication : `prep_voies.sh`, `sol_voies.sh`, `maj_voies.sh`.

### Fausses bosses du sol

Le terrain lissé à un mètre transformait en butte ce que le LiDAR voit au pied des murs : une plate-forme d'un mètre de haut porte Saint-Roch, du sol deviné sous les bâtiments ailleurs.

- `code/voies/bosses.py <secteur> écrire` repère les buttes posées sur un sol plat et les ramène au niveau alentour : 368 endroits dans les dix secteurs, 2,45 m au plus. Talus, digues, ronds-points, terrasses et pelouses bombées restent en place.
- `code/voies/bosses_dalles.py écrire` reporte la correction dans la visite : sol, pieds de murs, arbres, lampadaires, voitures, passants. Les portes et vitrines descendent jusqu'au nouveau sol sans changer de hauteur en tête.
- À relancer, dans cet ordre, après `terrain.py`, `aplanit.py` et `sol_passages.py`. Le second script garde les fichiers d'origine et refuse un deuxième passage sur des dalles déjà corrigées.

### Pont de l'Europe

Modelé dans `code/sudouest/src/europe.py`, sur le bras d'Avignon du Rhône.

- Relevé dans le LiDAR HD : axe, pente du tablier, bombement, murets, garde-corps, place des deux piles (100,9 m entre axes), ducs-d'Albe.
- Repris du diagnostic publié par le Cerema : trois travées (60,55 m, 100,90 m, 60,55 m), deux caissons à âmes inclinées, 4,90 m de haut sur pile et 1,80 m au milieu.
- Supposé : largeur des caissons, forme des piles, courtes travées au-dessus des quais, forme des mâts (espacés de 25,4 m d'après l'orthophoto). Les panneaux n'ont pas de texte.
- On marche sur les passages de service et sous le pont, sur les deux rives. Le garde-corps arrête le promeneur (`visite/main.js`, fonction `dans`).
- Circulation : 10 itinéraires dans les deux sens et 6 trajets de passants (`code/src/vie_europe.py`, à relancer après `vie_voies.py`).
- Deux petits ponts routiers ajoutés au-dessus de l'ancienne voie ferrée des quais, dont un boulevard Saint-Dominique : la chaussée plongeait dans la tranchée.
- De loin, les ponts Daladier et de l'Europe gardent une forme simple tant que leur dalle n'est pas chargée (`code/src/relais.py`).

### Pont ferroviaire sur le Rhône

Le pont ferroviaire classique, en aval du pont de l'Europe, remplace le volume simple tiré de la BD TOPO. Il est dans le décor lointain : on le voit, on ne le parcourt pas.

- Relevé : LiDAR HD de l'IGN, bande de 70 m de large, 672 342 points (`voies/lidar_rail.py`).
- Mesures : 557 m de treillis, 8 travées (58,6 m, six de 73 m, 60,4 m), treillis au pas de 3,655 m, dessus des poutres à 31,55 m, voies à 24,4 m.
- Écart entre le modèle et les points du treillis : 0,21 m en médiane, 0,39 m pour 90 % des points.
- Supposés : intérieur des culées, appareils d'appui, détail des assemblages, bas des piles sous l'eau.
- Poids : 26 588 triangles, 13 Ko de plus dans `ville.bin`. Modèle : `loin/pont_rail.py`.
- Depuis le pont de l'Europe, à plus de 1 km, il n'apparaît que comme un trait fin à l'horizon.

### Intérieurs

Un intérieur n'est ajouté que s'il existe des photos, un plan ou un relevé fiables. Le hall de l'université et son grand escalier sont les premiers. Ils ne sont dessinés qu'à proximité de la porte.

## Île de la Barthelasse et Villeneuve

Toute l'île (954 ha) se parcourt à pied ou à vélo, avec deux niveaux de détail.

- Deux carrés détaillés de 784 m de côté, comme le reste de la ville : le nord-est de l'île face au palais (`code/ile/src`) et la rive de Villeneuve-lès-Avignon avec la Tour Philippe-le-Bel (`code/villeneuve/src`). 965 façades, toutes dessinées par règles.
- Le reste est simplifié (`code/loin/ile.py`) : relief au pas de 5 m, 55,6 km de routes goudronnées, 25,6 km de chemins, 14,9 km de sentiers, 65 189 arbres. Les bâtiments y sont de simples volumes.
- Relevé : contour, haies, vergers et bois (BD TOPO), relief (IGN), routes, chemins et parkings (OpenStreetMap). Supposés : essences, écartement des rangs de vergers, cultures.
- Sol des deux carrés : `code/voies/campagne.py` sépare herbe, terre et enrobé d'après l'orthophoto ; `code/voies/couture_ile.py` fond la limite entre les deux carrés.
- Pont du Royaume (`code/ouest/src/royaume.py`) : axe OpenStreetMap ; largeurs et hauteurs des deux extrémités mesurées dans le LiDAR HD. Le LiDAR manque au milieu : ce profil, l'épaisseur du tablier et les piles sont supposés.
- Tour Philippe-le-Bel (`code/villeneuve/src/tour_bel.py`) : plan et hauteurs du LiDAR HD, détails d'après des photos libres de Wikimedia Commons, consultées et non reproduites. Faces nord et est non documentées, laissées sobres.
- Circulation : 36 trajets de voitures et 46 de passants (`code/src/vie_ile.py`), inventés à partir du tracé des routes.

## Commandes au doigt

`visite/mobile.js` s'active sur un écran tactile, ou sur ordinateur en ajoutant `?tactile` à l'adresse.

- Marcher : pousser le manche en bas à gauche, plus loin pour courir. Toucher le sol suffit aussi : le visiteur s'y rend, et s'arrête devant un obstacle ou au bord de l'eau.
- Regarder : glisser le doigt ailleurs sur l'image.
- En vue d'ensemble, « Plan » ramène là où l'on était, et toucher la carte fait descendre au lieu connu le plus proche.
- Les menus sont des volets en bas d'écran, sur le côté en paysage. On les ferme en les tirant ou avec la croix.
- Trois conseils s'affichent l'un après l'autre à la première visite. « Réglages » permet de les revoir.
- Contrôlé dans un navigateur réglé aux tailles 320 × 568, 375 × 812 et 740 × 360, avec des gestes simulés.

## Ajouter un quartier

1. Télécharger LiDAR HD, BD TOPO, BD ORTHO et OpenStreetMap pour un carré d'environ 750 m.
2. Lancer la même chaîne : terrain, bâtiments, revêtements, scène, export, dalles, lumière.
3. Lire les façades sur Panoramax, puis modeler à la main les monuments. C'est l'étape la plus longue et la seule qui distingue un quartier fidèle d'un quartier plausible.

Au-delà des secteurs détaillés, la ville existe déjà en volumes simples.

## Droits sur les relevés

Les reliefs du Palais des Papes, la rue Banasterie, le Rocher des Doms et la Villa Créative s'appuient sur les relevés 3D de l'auteur. Les relevés sont sous licence CC BY-NC 4.0 ; les formes simplifiées fondues dans les cartes suivent l'ODbL.
