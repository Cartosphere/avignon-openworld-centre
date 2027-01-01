# Avignon en 3D, à hauteur de piéton

**[Ouvrir la visite dans le navigateur](https://cartosphere.github.io/avignon-openworld-centre/)** : à pied, à vélo ou en voiture, de jour comme de nuit. La ville se charge au fil de la marche. Place de l'Horloge : environ 104 Mo sur ordinateur, 46 Mo sur téléphone. Les relevés 3D s'ajoutent quand on s'en approche : jardin du Rocher des Doms (44 Mo, ou 22 Mo sur téléphone) et Villa Créative (37 Mo, ou 10 Mo).

![Palais des Papes](docs/images/palais.jpg)

| | |
|---|---|
| ![Rue de la République](docs/images/republique.jpg) | ![Tramway devant les remparts](docs/images/tram.jpg) |
| ![Palais des Papes, la nuit](docs/images/palais_nuit.jpg) | ![Vue d'ensemble](docs/images/ensemble.jpg) |

## Contenu

- `visite/` : la visite (Three.js, fichiers statiques). En local : `node demarrer.mjs` dans ce dossier.
- `openworld.json` et `openworld/` : la carte du centre, au format [OpenWorld France](https://github.com/Open3DWorld/openworldfrance). La carte de la gare est dans [avignon-openworld-gare](https://github.com/Cartosphere/avignon-openworld-gare).
- `code/` : les scripts de fabrication (Python). Les données sources ne sont pas incluses.
- `docs/METHODE.md` : la méthode détaillée, avec ce qui est relevé et ce qui est interprété.

## Fidélité

Volumes et hauteurs viennent du LiDAR HD de l'IGN. 911 façades sont redessinées en 3D d'après des photos Panoramax ; 3 581 façades sans photo exploitable suivent des règles d'architecture par rue et par époque, comme les 3 105 façades courantes du quartier des Teinturiers et de l'université, les 6 348 des trois quartiers le long des voies ferrées (sud-est, route de Lyon, sud-ouest) et les 559 du quartier de la Ligne. Dix-huit passages sous les voies se traversent à pied ou à vélo ; leurs intérieurs, invisibles pour le LiDAR, sont estimés. Dans 137 rues, le revêtement est lu sur des photos Panoramax ; ailleurs il vient d'OpenStreetMap. Aux allées de l'Oulle, le pont Édouard-Daladier, les bateaux à quai et les berges sont placés et dimensionnés d'après le LiDAR et l'orthophoto ; garde-corps, lampadaires et détail des bateaux sont supposés. Ornements, mobilier et plantes sont en partie interprétés. Passants, voitures et passages du tram sont inventés. Cette maquette n'est pas un document de mesure.

Le pont de l'Europe est modelé d'après le LiDAR HD et le [diagnostic publié par le Cerema](https://piles.cerema.fr/IMG/pdf/diagnostic_pont_de_l_Europe_cle26dc73.pdf) ; on le traverse à pied et on passe dessous. En aval, le pont ferroviaire à treillis est modelé d'après le LiDAR HD ; il fait partie du décor lointain et ne se parcourt pas.

L'île de la Barthelasse se parcourt en entier : deux carrés détaillés, face au palais et à Villeneuve-lès-Avignon, et le reste en version simplifiée (relief, routes, haies et vergers relevés ; bâtiments réduits à des volumes). Le pont du Royaume mène à la Tour Philippe-le-Bel ; le milieu de son profil, l'épaisseur du tablier et les piles sont supposés.

La voiture se conduit librement dans les rues qui lui sont ouvertes. Feux, stops, cédez-le-passage et sens uniques viennent d'OpenStreetMap ; la durée des feux est supposée. La circulation les respecte. Les passants attendent au bord, contournent les obstacles et regardent le visiteur ; ces comportements sont imaginés, pas mesurés.

Au nord-est, le quartier de la Ligne : portes de la Ligne et Saint-Joseph, poterne Saint-Lazare, quai bas et ses escaliers. Les portes se traversent à pied. Tracés et hauteurs viennent de la BD TOPO et du LiDAR HD ; l'intérieur des passages et les garde-corps sont estimés. Treize lampadaires et quinze bateaux amarrés (hôtel-restaurant, péniches d'habitation, vedettes) sont placés d'après l'orthophoto IGN ; feux et panneaux viennent de relevés sur photos Panoramax, à 1 ou 2 m près. Le bac du Rocher des Doms relie le quai à la Barthelasse : on peut monter à bord. Sa cadence et la durée des feux sont supposées.

Sur téléphone : un manche pour marcher, un doigt pour regarder, ou toucher le sol pour s'y rendre.

La fiche `openworld.json` garde `autorisation_affichage` à `false` : la carte n'est pas encore proposée à OpenWorld France.

## Sources

- IGN : LiDAR HD, BD TOPO, BD ORTHO (Licence Ouverte 2.0)
- © les contributeurs OpenStreetMap (ODbL 1.0)
- Panoramax : campagne d'octobre 2024, producteur SOGEFI (Licence Ouverte 2.0) ; autres photos de 2017 à 2026 comme référence de formes (Licence Ouverte 2.0 et CC BY-SA 4.0)
- Fotoshi : photos de @jlzimmermann (CC BY 4.0), consultées et non reproduites, pour les monuments du square Agricol-Perdiguier, les devantures de la rue de la République et une devanture de la place des Corps-Saints
- Relevés 3D de Cartosphere : place du Palais, rue Banasterie, Rocher des Doms, Villa Créative

## Licences

| Élément | Licence |
|---|---|
| Code et visite | [PolyForm Noncommercial 1.0.0](LICENSE) : usage non commercial. Pour un usage commercial, contactez Cartosphere. |
| Relevés 3D de Cartosphere, dont le jardin du Rocher des Doms (`visite/data/parc*.bin`) et la Villa Créative (`visite/data/villa*.bin`) | [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.fr) |
| Modèles 3D (`*.glb`, `visite/data/dalles/`, `visite/data/loin/`) et données tirées d'OpenStreetMap (enseignes, plaques de rue, mobilier, arbres, voies du tram, tracé de la balade, revêtements, stationnement et itinéraires) | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) |
| Three.js et three-mesh-bvh (`visite/js/`) | MIT, voir `visite/js/LICENCES.txt` |

Contient des données d'OpenStreetMap, © les contributeurs [OpenStreetMap](https://www.openstreetmap.org/copyright), disponibles sous licence ODbL.
