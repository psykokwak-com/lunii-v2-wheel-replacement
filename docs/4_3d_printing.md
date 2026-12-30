# 4. Imprimer les pièces

[← 3. Câblage de la Lunii](3_lunii_wiring.md) · Suite : [5. Manuel de montage (PDF) →](assembly_manual.pdf)

## Le plus simple : le plateau complet

Ouvrez [`3d_printing/lunii_plate.3mf`](../3d_printing/lunii_plate.3mf) dans Bambu Studio. Il est réglé pour une Bambu Lab X1C, buse de 0,4 mm : environ **54 min et 19 g** de PLA, avec un seul changement de couleur (blanc, puis rouge).

Il manque seulement le gabarit de limage, à imprimer à part : `stl/0_filing_jig.stl`.

## Avec une autre imprimante

| Fichier (`3d_printing/stl/`) | Qté | Rôle |
|---|---|---|
| `0_filing_jig.stl` | 1 | Guide pour limer les 2 encoches |
| `1_body.stl` | 1 | Corps, avec ses ergots anti-rotation |
| `2_cover.stl` | 1 | Couvercle |
| `3_key_x2.stl` | 2 | Touches, identiques |
| `4_foot_x4.stl` | 4 | Pieds |

Réglages : PLA, couches de 0,2 mm, **4 parois** pour que les vis tiennent, sans supports, lissage du dessus conseillé.

## Choisir l'orientation des touches

- **Touches à gauche et à droite**, comme sur les photos : c'est l'orientation du manuel.
- **Touches l'une au-dessus de l'autre** : montez le module tourné d'un quart de tour.

C'est une affaire de goût, mais décidez **avant de limer** : les encoches fixent l'orientation.

Les 4 pieds s'appuient sur la carte de la Lunii. Leur position a été étudiée pour des touches l'une au-dessus de l'autre ([zones d'appui](images/feet_position.jpg), écran vers le haut). Avec des touches à gauche et à droite, le module se monte et fonctionne aussi, mais **vérifiez qu'aucun pied ne force sur un composant**, en particulier près de R85.

## Modifier les pièces

Toutes les cotes sont en tête de [`3d_printing/parts.py`](../3d_printing/parts.py) :

```
pip install cadquery
python 3d_printing/parts.py
```

Le script contrôle d'abord que rien ne se touche, puis recrée les STL, `assembly.step` et l'aperçu. Le plateau `.3mf` est à refaire dans Bambu Studio.

Les cotes les plus utiles :

| Cote | Valeur | Rôle |
|---|---|---|
| `SURCOTE` | 0,25 mm | Augmente le rayon du corps s'il bouge dans la façade |
| `H_PIED` | 4 mm | Hauteur des pieds |
| `JEU_TOUCHE`, `JEU_BARRE` | 0,5 et -0,1 mm | Jeu des touches (total : 0,4 mm) |
| `SAILLIE` | 1 mm | Longueur des ergots |
| `H_CAV` | 9,5 mm | Hauteur maximale du cavalier au-dessus de la carte |
