# 3. Souder le câble dans la Lunii

[← 2. Programmation](2_programming.md) · Suite : [4. Impression 3D →](4_3d_printing.md)

⚠️ Débranchez l'USB **et la batterie** avant de commencer.

1. Ouvrez la Lunii et dessoudez le commutateur de la molette, repéré **K1**.
2. Orientez la Lunii : **écran à droite**, haut-parleur en haut, batterie en bas.
3. Soudez les 6 fils du câble comme ci-dessous.
4. Contrôlez au multimètre qu'il n'y a pas de court-circuit entre deux fils.

![Plan de soudure, écran à droite](images/lunii_wiring.svg)

| Broche J1 | Repère | Fil * | À relier sur la Lunii |
|---|---|---|---|
| 1 | 3V | **noir** | 3,3 V : broche 1 de J10 |
| 2 | G | **rouge** | Pastille C, le commun de la molette (masse) |
| 3 | 1 | blanc | Pastille 1 |
| 4 | 2 | jaune | Pastille 2 |
| 5 | 4 | orange | Pastille 4 |
| 6 | 8 | vert | Pastille 8 |

\* **Couleurs du câble acheté pour ce projet : elles peuvent être différentes sur le vôtre.** Fiez-vous aux repères imprimés sur la carte et contrôlez chaque fil au multimètre.

⚠️ Sur ce câble, **le noir est le 3,3 V et le rouge est la masse**, à l'inverse de l'habitude.

## Le résultat

![Câble soudé](../photos/07_cable_soldered.jpg)

Le fil noir passe sous l'écran pour rejoindre J10, près du lecteur de carte SD.

## Si une pastille est arrachée

Cela peut arriver en dessoudant la molette. C'est le cas de la pastille 4 sur les photos de ce projet. Le fil orange y est soudé sur le petit trou voisin, avec un pont jusqu'au point commun de R80 et C72, et la ligne fonctionne de nouveau.
