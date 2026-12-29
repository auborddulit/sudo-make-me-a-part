# Déflecteur de bout des doigts pour guidon droit (G2 élégant)

Coque imprimée qui coupe le vent devant le bout des doigts, pour un vélo cargo à guidon droit, en roulant avec l'index et le majeur posés sur le levier de frein. Elle se visse dans l'embout du guidon et se tient côté potence par un collier serflex. La même pièce sert à gauche et à droite. Encombrement : 104 × 80 × 175 mm.

![Aperçu du déflecteur](apercu.png)

## Principe

- **Coque en V (profil G2)** devant les doigts. La pointe du V sépare l'air, et le bout des doigts se retrouve dans une zone d'air lent. En simulation 2D, l'air au bout des doigts passe de **27 % du vent à main nue à environ 5 %**, ce qui fait à peu près deux fois moins de chaleur perdue.
- **Forme** : flèche (le profil fait 85 % de sa taille côté embout et 100 % côté doigts), bombé de 5 % au milieu, épaisseur en profil d'aile (3,2 mm au nez, 1,9 mm aux bords). Les bords libres sont en courbe tendue, et le nez passe d'une courbe douce (rayon 16 mm) côté embout à une arête vive côté potence.
- **Flasque d'embout** : bombé, avec trois traverses en éventail qui partent de la vis et trois fenêtres. Une entretoise conique de Ø 26 à 32 mm fait la transition avec la poignée.
- **Joue côté potence** : en retrait de 2 mm, elle referme le V avec 12 mm de jeu autour des doigts et du levier, freinage à fond compris.
- **Équerre** : une patte à section en profil d'aile (14 × 3,4 mm) naît sous la lèvre, avec le bord de fuite aligné sur celui de la lèvre. Elle passe à plat sous le collier du levier, puis remonte (pli de rayon 7 mm) jusqu'à une selle évasée. Le serflex affleure dans une gorge et passe dans un tunnel sous la selle.

## Impression

| Réglage | Valeur |
|---|---|
| Matière | PETG ou ASA (le PLA devient cassant au froid et ramollit au soleil) |
| Quantité | 2, identiques |
| Orientation | posée sur le flasque, comme dans `export/` |
| Supports | sous la patte et la selle ; sous le flasque aussi, car il est bombé de 1,6 mm (ou `DOME = 0` pour une face plate) |
| Parois / remplissage | 4 parois, 25 % |
| Filament | 58,5 cm³ de volume, environ 60 à 75 g par pièce |

Imprimer d'abord une seule pièce et vérifier le montage avant la deuxième.

## Montage

- **Embout** : un expandeur d'embout de guidon M6, adapté au diamètre intérieur du guidon (souvent 17 à 19 mm en alu), et une vis M6 d'environ 50 à 60 mm. La tête de vis se loge dans le lamage du flasque.
- **Côté potence** : un serflex de 5,5 mm de large au maximum. Il passe dans le tunnel sous la selle, puis dans la gorge, et fait le tour du guidon. Placer la tête de serrage sur le dessus du guidon, côté cycliste.
- Vérifier que le levier, serré à fond, ne touche ni la joue ni l'équerre, et que rien ne cogne la caisse ou le cadre quand le guidon est tourné à fond.

## Réglages principaux

Tous les réglages sont en haut de `source/deflecteur_g2_elegant.py`.

| Paramètre | Valeur | Rôle |
|---|---|---|
| `D_GUIDON` | 22,2 mm | diamètre du guidon à la poignée |
| `LARGEUR` | 130 mm | largeur couverte depuis le bout du guidon |
| `PROFIL` | G2 | les 4 points du V autour de l'axe du guidon |
| `EP_NEZ`, `EP_BORD` | 3,2 / 1,9 mm | épaisseur au nez et aux bords |
| `FLECHE`, `BOMBE` | 0,85 / 0,05 | flèche côté embout et bombé latéral |
| `R_NEZ_EMBOUT`, `R_NEZ_DOIGTS` | 16 / 0,3 mm | nez courbe côté embout, arête côté potence |
| `MOTIF_FLASQUE` | `"traverses"` | aussi `"forces"` (dessin optimisé) ou `"cellules"` |
| `DOIGTS_LEVIER`, `JEU_MAIN` | 8 points, 12 mm | position des doigts et du levier, jeu de la découpe |
| `DY_COLLIER` | 25 mm | décalage de la selle vers la potence, au-delà de la coque |
| `CORDE_PATTE`, `EPAIS_PATTE`, `L_NAISSANCE` | 14 / 3,4 / 22 mm | section de l'équerre et longueur de sa naissance sous la lèvre |

## Corrections

| Si… | Modifier |
|---|---|
| la coque frotte sur la main côté embout | `FLECHE` à 0,9 |
| le levier touche l'équerre | `DY_COLLIER` plus grand |
| la joue touche le levier ou la durite | `JEU_MAIN` plus grand, ou corriger `DOIGTS_LEVIER` |
| le serflex passe mal | `GORGE` et `FENTE` plus larges |
| le guidon n'est pas en 22,2 mm | `D_GUIDON` |
| le flasque doit poser à plat | `DOME = 0` |

## Fichiers

- `source/deflecteur_g2_elegant.py` : le modèle paramétrique (Python : `manifold3d`, `trimesh`, `numpy`, `scipy`, `matplotlib`). Il produit `deflecteur_G2_elegant.stl` dans le repère du guidon, en environ 6 minutes.
- `source/topo_flasque_A.py`, `source/topo_flasque_A.npz` : l'optimisation topologique 2D du flasque, qui n'est utile que pour `MOTIF_FLASQUE = "forces"`.
- `source/simulation-air/` : la simulation 2D de l'écoulement (méthode de Boltzmann sur réseau en C, `geom.py` pour les formes testées, `plot.py` pour les figures).
- `export/deflecteur.stl` : une pièce, posée sur le flasque, prête à trancher.
- `export/deflecteur-x2.3mf` : deux pièces côte à côte (219 × 80 mm au sol).

## Étapes de conception

1. Simulation 2D de l'air autour d'une main posée sur le levier. Ont été comparés un écran classique, une cuillère, une coque partant des jointures, une coque coupée, et un V compact. Le V (G2) protège le bout des doigts aussi bien que les autres avec 40 % de matière en moins.
2. Spoilers en haut et déflecteurs en dessous testés : aucun gain net. Les spoilers aggravent même les choses, parce qu'ils poussent plus d'air dans la poche devant les doigts.
3. Travail de forme : arrondis, flèche, bombé, épaisseur en aile, nez qui passe de la courbe à l'arête, joue en retrait.
4. Flasque : cellules Voronoï, dessin optimisé, puis trois traverses. Ce dernier dessin a été retenu après une comparaison de rigidité de trois variantes simples.
5. Côté potence : lame organique, puis équerre pliée à section profilée. Sa jonction avec la lèvre a été reprise pour qu'elle naisse dans la lèvre.

## État

Pas encore imprimé. Le modèle est d'un seul tenant et étanche. À vérifier :

- le diamètre du guidon et son diamètre intérieur pour l'expandeur ;
- la position réelle du levier et des doigts (`DOIGTS_LEVIER`), et la course du levier près de l'équerre ;
- le passage du serflex dans la gorge et le tunnel ;
- la protection réelle au froid : la simulation est en 2D et l'écoulement y est plus lent que le vrai, donc les pourcentages sont des ordres de grandeur.
