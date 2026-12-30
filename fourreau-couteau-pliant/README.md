# Fourreau à ressort pour petit couteau pliant

Fourreau d'une seule pièce pour un couteau pliant fermé de 88 mm, type Douk-Douk petit modèle. Le couteau coulisse vers sa boucle et se clipse sur une lame-ressort imprimée. Encombrement : 86 × 60 × 8 mm.

Deux versions, de même encombrement :

| | Sans crayon | Avec crayon IKEA |
|---|---|---|
| Fichiers à trancher | `export/fourreau.stl`, `.3mf` | `export/fourreau-crayon.stl`, `.3mf` |
| Modèle | `source/fourreau.scad` | `source/fourreau-crayon.scad` |
| Plat du dessus | 8 mm | 19 mm |
| Rayon des arcs | 46 mm | 30 mm |
| Angle au socle | 34° | 43° |

![Fourreau sans crayon](apercu.png)

![Fourreau avec crayon](apercu-crayon.png)

## Principe

- **Sortie** : 4 mm de manche et la boucle dépassent. On tire sur la boucle.
- **Ressort** : bras souple de 36 × 2,4 mm dans la paroi, avec un bossage à 66 mm du bout fermé, là où les creux de la lame et du manche se superposent. Il s'écarte d'environ 2 mm au passage.
- **Cavité** : forme balayée par le couteau quand il coulisse, et non son empreinte exacte, qui le bloquerait.
- **Forme** : dessous plat de 60 mm, reliés au dessus par deux grands arcs qui lui sont tangents. Les bouts sont droits.
- **Boucle** : elle passe à l'air libre à la sortie, sans toit ni fond, pour gagner de l'épaisseur.
- **Crayon** (version crayon) : logement pour un crayon de 7 × 87 mm, du côté opposé au ressort, ouvert vers la même sortie. Il dépasse de 3 mm et une languette de 20 mm le retient. Un creux de 37 mm, aux pentes douces, le découvre à mi-hauteur pour le pousser du pouce.
- **Fenêtre** au-dessus du ressort : elle évite un pont à l'impression.
- **Sens** : boucle vers la sortie, dos du manche contre la paroi opposée au ressort.

## Impression

| Réglage | Valeur |
|---|---|
| Matière | PETG (le PLA risque de fatiguer au niveau du ressort) |
| Orientation | à plat, fenêtre vers le haut |
| Supports | aucun |
| Couche | 0,12 mm conseillé, les marches se voient sur les pentes douces |

Dégager les fentes autour du ressort et de la languette avant d'insérer le couteau et le crayon.

## Cotes

| Paramètre | Valeur | Origine |
|---|---|---|
| `longueur_manche` | 88 mm | publiée par des revendeurs |
| `largeur_manche` | 16,9 mm | relevée sur photo |
| creux à 66 mm | 14,6 mm | relevé sur photo |
| `epaisseur_rivets` | 5,9 mm | estimée, têtes de rivets comprises, sans la boucle |
| `largeur_boucle` | 6 mm | estimée |
| `crayon_diametre`, `crayon_longueur` | 7 × 87 mm | publiées |

## Corrections

| Si… | Modifier |
|---|---|
| le couteau tient mal | `serrage` à 0,5 ou `epaisseur_ressort` à 2,8 |
| c'est trop dur à sortir | `epaisseur_ressort` à 2 |
| le ressort tombe à côté du creux | `position_ressort` |
| ça frotte sur les côtés | `jeu` |
| le crayon glisse | `serrage_crayon` à 0,6 |
| le crayon force | `jeu_crayon` à 0,7 |
| le crayon dépasse trop ou pas assez | `sortie_crayon` |
| ça frotte dessus ou dessous | `jeu_epaisseur` ou `epaisseur_rivets` |

OpenSCAD affiche la flèche, la déformation et la poussée estimée du ressort.

## Fichiers

- `source/fourreau.scad` : le fourreau paramétrique (OpenSCAD, panneau Customizer). Toute correction s'y fait et vaut pour les deux versions.
- `source/fourreau-crayon.scad` : la version crayon. Elle reprend `fourreau.scad` et n'en change que trois réglages ; garder les deux fichiers ensemble.
- `source/couteau-et-empreinte.scad` : le volume du couteau et son empreinte en négatif, ouvert ou fermé.
- `export/fourreau.*`, `export/fourreau-crayon.*` : prêts à trancher.
- `export/empreinte-*.stl` : blocs avec le couteau en creux.
- `export/couteau-*.stl` : volume plein, lame plate sans biseau.

## Étapes de conception

1. Volume simple d'après les cotes publiées, largeur estimée à 20 mm. Abandonné.
2. Contour relevé sur une photo de profil : largeur ramenée à 16,9 mm, modèle paramétrique et empreintes.
3. Fourreau coulissant à ressort. Une simulation en 2D du coulissement ne montre de contact qu'avec le ressort. La place derrière son bout libre a été augmentée.
4. Dessous élargi à 60 mm, grands arcs tangents au dessus, épaisseur réduite de 9,7 à 8 mm.
5. Version avec logement pour crayon ajoutée à côté de la version simple.

## État

Pas encore imprimé. À vérifier :

- l'épaisseur aux rivets et la largeur au creux, au pied à coulisse ;
- la position fermée de la lame, calculée par rotation et non relevée sur photo ;
- le crayon dans sa plus grande largeur (8 mm au maximum) ;
- la tenue du ressort et de la languette (calculée, pas testée).
