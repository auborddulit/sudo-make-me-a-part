# Fourreau à ressort pour petit couteau pliant

Fourreau d'une seule pièce pour un couteau pliant fermé de 88 mm, type Douk-Douk petit modèle. Le couteau coulisse vers sa boucle et se clipse sur une lame-ressort imprimée. Un logement à côté reçoit un petit crayon IKEA (7 × 87 mm). Encombrement : 86 × 60 × 8 mm.

![Aperçu du fourreau](apercu.png)

## Principe

- **Sortie** : 4 mm de manche et la boucle dépassent. On tire sur la boucle.
- **Ressort** : bras souple de 36 × 2,4 mm dans la paroi, avec un bossage à 66 mm du bout fermé, là où les creux de la lame et du manche se superposent. Il s'écarte d'environ 2 mm au passage.
- **Cavité** : forme balayée par le couteau quand il coulisse, et non son empreinte exacte, qui le bloquerait.
- **Crayon** : logement du côté opposé au ressort, ouvert vers la même sortie. Il dépasse de 3 mm et une languette de 20 mm dans la paroi le retient. Un creux de 37 mm, aux pentes douces, le découvre à mi-hauteur pour le pousser du pouce.
- **Forme** : dessous plat de 60 mm, dessus plat sur 19 mm (`largeur_plat`), reliés par deux arcs de 30 mm de rayon, tangents au dessus et arrivant à 43° sur le socle. Le socle est décalé de 3 mm vers le crayon (`decalage`) pour centrer le contenu sous les arcs. Les bouts sont droits.
- **Boucle** : elle passe à l'air libre à la sortie, sans toit ni fond, pour gagner de l'épaisseur.
- **Fenêtre** au-dessus du ressort : elle évite un pont à l'impression.
- **Sens** : boucle vers la sortie, dos du manche contre la paroi opposée au ressort.

## Impression

| Réglage | Valeur |
|---|---|
| Matière | PETG (le PLA risque de fatiguer au niveau du ressort) |
| Orientation | à plat, fenêtre vers le haut |
| Supports | aucun |

Dégager les fentes autour du ressort et de la languette avant d'insérer le couteau et le crayon.

## Cotes

| Paramètre | Valeur | Origine |
|---|---|---|
| `longueur_manche` | 88 mm | publiée par des revendeurs |
| `largeur_manche` | 16,9 mm | relevée sur photo |
| creux à 66 mm | 14,6 mm | relevé sur photo |
| `epaisseur_rivets` | 5,9 mm | estimée, têtes de rivets comprises, sans la boucle |
| `largeur_boucle` | 6 mm | estimée |
| crayon | 7 × 87 mm | publiée |

## Corrections

| Si… | Modifier |
|---|---|
| le couteau tient mal | `serrage` à 0,5 ou `epaisseur_ressort` à 2,8 |
| c'est trop dur à sortir | `epaisseur_ressort` à 2 |
| le ressort tombe à côté du creux | `position_ressort` |
| ça frotte sur les côtés | `jeu` |
| le crayon glisse | `serrage_crayon` à 0,6 |
| le crayon dépasse trop ou pas assez | `sortie_crayon` |
| le pouce manque de place | `longueur_creux` |
| le crayon force | `jeu_crayon` à 0,7 |
| ça frotte dessus ou dessous | `jeu_epaisseur` ou `epaisseur_rivets` |

OpenSCAD affiche la flèche, la déformation et la poussée estimée du ressort.

## Fichiers

- `source/fourreau.scad` : le fourreau paramétrique (OpenSCAD, panneau Customizer).
- `source/couteau-et-empreinte.scad` : le volume du couteau et son empreinte en négatif, ouvert ou fermé.
- `export/fourreau.stl`, `export/fourreau.3mf` : prêts à trancher.
- `export/empreinte-*.stl` : blocs avec le couteau en creux.
- `export/couteau-*.stl` : volume plein, lame plate sans biseau.

## Étapes de conception

1. Volume simple d'après les cotes publiées, largeur estimée à 20 mm. Abandonné.
2. Contour relevé sur une photo de profil : largeur ramenée à 16,9 mm, modèle paramétrique et empreintes.
3. Fourreau coulissant à ressort. Une simulation en 2D du coulissement ne montre de contact qu'avec le ressort. La place derrière son bout libre a été augmentée.
4. Logement pour crayon ajouté, puis dépassement réduit de 10 à 3 mm et creux ouvert pour le pouce. `crayon = false` redonne la version sans crayon.
5. Dessous élargi à 60 mm avec flancs courbes, épaisseur réduite de 9,7 à 8 mm. Quarts d'ellipse remplacés par de grands arcs tangents au dessus.
6. Contenu recentré pour porter le rayon des arcs de 22 à 30 mm, creux du pouce arrondi.

## État

Pas encore imprimé. À vérifier :

- l'épaisseur aux rivets et la largeur au creux, au pied à coulisse ;
- la position fermée de la lame, calculée par rotation et non relevée sur photo ;
- la tenue du ressort et de la languette (calculée, pas testée).
