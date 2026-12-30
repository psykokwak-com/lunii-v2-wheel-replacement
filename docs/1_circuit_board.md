# 1. La carte électronique

[← Retour à l'accueil](../README.md) · Suite : [2. Programmation →](2_programming.md)

Carte ronde de 37 mm de diamètre, 2 couches, logée dans le module.

| Dessus | Dessous |
|---|---|
| ![Dessus](../electronics/top_view.png) | ![Dessous](../electronics/bottom_view.png) |

![Schéma](../electronics/schematic.png)

La carte accepte un programmateur 5 V (Arduino, USBasp…) ou 3,3 V, câble de la Lunii débranché. Avec un ESP32, on programme **en 3,3 V uniquement**.

## Commander la carte

Tout est dans le dossier [`electronics/`](../electronics) :

| Fichier | Usage |
|---|---|
| `gerber_lunii_buttons_v3.zip` | À envoyer au fabricant pour les circuits imprimés |
| `jlcpcb/bom_jlcpcb.csv` et `jlcpcb/cpl_jlcpcb.csv` | Composants et positions, pour un assemblage par JLCPCB |
| `lunii_buttons_v3.kicad_pcb` | Carte modifiable dans KiCad |
| `schematic.svg` | Schéma en version vectorielle |
| `scripts/` | Scripts Python (KiCad) qui génèrent la carte et contrôlent ses liaisons |

Épaisseur de la carte : 1,6 mm. JLCPCB ajoute 2 petits trous sans marquage au bord pour l'assemblage : ils ne servent à rien ici.

Il reste à **souder soi-même l'embase J1** (JST PH 6 broches), côté dessous.

## Le cavalier JP1

| Position | Usage |
|---|---|
| **RUN** (broches 1 et 2) | Utilisation normale, alimentation par la Lunii |
| **PROG** (broches 2 et 3) | Programmation, alimentation par le programmateur |

Sans cavalier, la carte n'est pas alimentée.

Une fois la carte programmée, une goutte de soudure entre les broches 1 et 2 peut remplacer le cavalier. Il faudra l'enlever pour reprogrammer la carte.

⚠️ Ne reliez **jamais** les broches 1 et 3 : l'alimentation du programmateur arriverait dans la Lunii.

## Contrôler la carte avant de l'alimenter

Au multimètre, câble et programmateur débranchés, **sans cavalier** :

| Mesure | Résultat attendu |
|---|---|
| J1 : 3V et G | Pas de court-circuit |
| JP1 : broche du milieu et G | Pas de court-circuit |
| J3 : broches 2 et 6 | Pas de court-circuit |
| Trou 1 de J1 et broche 13 de l'ATtiny | 330 Ω |
| Trou 2 de J1 et broche 12 | 330 Ω |
| Trou 4 de J1 et broche 11 | 330 Ω |
| Trou 8 de J1 et broche 10 | 330 Ω |
| Broche 2 et G, bouton droit appuyé | 0 Ω environ |
| Broche 3 et G, bouton gauche appuyé | 0 Ω environ |

Les trous de J1 sont désignés par leur marquage : 3V, G, 1, 2, 4, 8.
