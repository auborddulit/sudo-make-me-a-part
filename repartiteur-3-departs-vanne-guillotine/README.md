# Répartiteur 3 départs, vannes guillotine

Trois vannes à plaque coulissante pour tuyau PVC de 50 mm, posées contre la paroi extérieure d'un regard béton 30 × 30. Deux plaques et un bouchon passent d'un emplacement à l'autre pour choisir le départ ouvert, sans ouvrir le regard.

> **À lire d'abord** : des vannes guillotine PVC 50 mm à coller existent dans le commerce (environ 15 à 46 € pièce, prix relevés le 26/12/2026). Avec leurs joints, elles sont le choix le plus sûr pour des eaux usées. Ce modèle n'a été ni imprimé ni testé.

## Principe

- **Corps monobloc** : l'embout de 50 mm traverse le disque jaune du regard, le tuyau de départ s'emboîte de l'autre côté.
- **Plaque orange « FERMÉ »** (× 2) : descend dans une glissière en U, sans blocage. Jeu de 0,4 mm par face, un léger suintement est attendu.
- **Bouchon vert « OUVERT »** (× 1) : couvre la glissière du départ ouvert.
- **Changer de départ** : retirer le bouchon, mettre dans l'emplacement libre la plaque du départ à alimenter, puis poser le bouchon sur ce départ. Il reste toujours une sortie ouverte.

## Impression

| Réglage | Valeur |
|---|---|
| Matière | ASA (UV, humidité), caisson fermé |
| Quantités | 3 vannes, 2 plaques, 1 bouchon |
| Orientation | vannes debout sur leur pied, plaques et bouchon à plat |
| Supports | sous l'embout des vannes uniquement, depuis le plateau |
| Parois / remplissage | 6 parois pour les vannes, 5 pour le reste, 100 % |
| Filament | environ 980 g, plus les supports |

Imprimer d'abord une vanne et une plaque, vérifier le coulissement, puis faire un essai à l'eau avant de remblayer.

## Montage

Mastic MS polymère autour de l'embout, contre le disque jaune, et sur le tuyau de départ. Trou d'environ 51 mm dans le disque.

## Fichiers

- `source/vanne.step`, `source/plaque.step`, `source/bouchon.step` : modèles éditables.
- `source/*.part.txt`, `source/main.asm.txt` : sources paramétriques des pièces et de l'assemblage. Le regard, le disque et le tuyau ne servent que de contexte.
- `export/*.stl` : une pièce par fichier, à imprimer selon les quantités ci-dessus.
- `export/repartiteur-plate-1.3mf`, `export/repartiteur-plate-2.3mf` : toutes les pièces disposées sur deux plateaux de 256 × 256 mm.

## Choix de conception

1. Première version : une vanne à l'intérieur du regard, plaque bloquée par une goupille. Abandonnée, la manœuvre devait se faire dehors et sans blocage.
2. Deuxième version : corps en trois pièces vissées. Abandonnée, deux joints par vanne enterrée et 24 vis.
3. Version actuelle : corps d'un seul bloc, imprimé debout pour garder la glissière sans supports.

## État

Pas encore imprimé. Sur le modèle, les pièces ne se touchent pas et la plaque coulisse sur toute sa course. Cotes à mesurer :

- **profondeur de l'axe du tuyau** : 100 mm par défaut (`depth`, à changer dans `vanne`, `plaque`, `bouchon` et `regard`) ;
- **paroi du regard** : 25 mm supposés ;
- **diamètre réel du tuyau** : 50 mm supposés ;
- **disque jaune** : diamètre et épaisseur supposés.

À régler avant la pose :

- vérifier que le regard convient : un regard pluvial est déconseillé pour la répartition en assainissement individuel ;
- faire valider l'installation par le SPANC ;
- ne jamais descendre ni se pencher dans une fosse (H₂S).

Faites vérifier la conception par une personne qualifiée avant usage.
