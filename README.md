# Lunii V2 : remplacer la molette par 2 boutons

La molette de sélection de la boîte à histoires Lunii V2 finit parfois par tomber en panne. Ce projet la remplace par un module à **2 boutons, précédent et suivant**, qui prend sa place dans la façade.

![La Lunii avec ses deux boutons](photos/13_final_result.jpg)

- **Aucune modification logicielle de la Lunii :** une petite carte imite les signaux de la molette d'origine.
- **Tout est fourni :** carte électronique, programme, pièces à imprimer en 3D et manuel de montage.
- **Projet terminé :** le module est monté et fonctionne depuis le 30 décembre 2026.

> **Des modules vous intéressent ?** J'en ai quelques-uns en stock. Contactez-moi en ouvrant une [issue](https://github.com/psykokwak-com/lunii-v2-wheel-replacement/issues).

> **Réalisé par une IA.** L'intégralité du projet (électronique, programme, pièces 3D, documentation) a été réalisée par **Claude Opus 5.6**, d'Anthropic, à partir de mes demandes. Je me suis chargé des soudures, de l'impression, du montage et des essais.

## Pourquoi la molette tombe en panne

Sur la Lunii V2, la grosse molette est fixée sur un commutateur rotatif qui **ne tient à la carte que par ses soudures**. Chaque fois qu'on la tourne ou qu'on appuie dessus, l'effort passe par ces soudures, qui finissent par lâcher. On ne peut plus choisir correctement une histoire, alors que le reste de la boîte marche encore.

Il y a deux façons de réparer :

| Solution | Avantage | Inconvénient |
|---|---|---|
| **Remplacer le commutateur** par un neuf (la référence RM3HAF-10 a été signalée comme compatible, je ne l'ai pas essayée) | Rapide, la Lunii garde sa molette | Les soudures subissent les mêmes efforts : chez moi, elles ont de nouveau lâché |
| **Installer ce module à 2 boutons** | Le boîtier s'appuie sur la façade, les soudures ne portent plus que des fils | Plus long à réaliser |

## Comment ça marche

La molette d'origine est un commutateur à 10 positions. Selon la position, elle relie à la masse une partie de 4 lignes, nommées 1, 2, 4 et 8. La Lunii maintient ces lignes à 3,3 V et réagit aux **changements** de position.

La carte du module contient une puce ATtiny84A qui fait la même chose avec 2 boutons :

| Action | Effet |
|---|---|
| Appui court | Un choix en avant ou en arrière |
| Appui long (plus de 0,7 s) | Défilement, un choix toutes les 0,4 s |
| Aucun appui | La puce dort et ne consomme presque rien |

Elle ne fait que relier les lignes à la masse ou les relâcher, comme la molette. Elle n'envoie jamais de tension vers la Lunii.

![Le module assemblé, en coupe, éclaté, et le gabarit de limage](3d_printing/preview.png)

## Fabriquer le module

| Étape | Guide |
|---|---|
| 1. Commander et contrôler la carte | [Carte électronique](docs/1_circuit_board.md) |
| 2. Programmer la puce | [Programmation](docs/2_programming.md) |
| 3. Souder le câble dans la Lunii | [Câblage de la Lunii](docs/3_lunii_wiring.md) |
| 4. Imprimer les pièces | [Impression 3D](docs/4_3d_printing.md) |
| 5. Assembler et tester | [Manuel de montage illustré (PDF)](docs/assembly_manual.pdf) |

La liste des pièces, avec leurs références, est dans la [nomenclature](docs/bom.xlsx).

**Il vous faut aussi :** un fer à souder, un multimètre, un programmateur (voir ci-dessous), une imprimante 3D, une petite lime plate et un tournevis pour vis M2.

### Programmer la puce

La carte a un connecteur **ISP 6 broches standard** (J3). N'importe quel programmateur AVR convient :

| Programmateur | Remarque |
|---|---|
| **Arduino Uno ou Nano** | La méthode classique, avec l'exemple « ArduinoISP » de l'IDE Arduino |
| **USBasp ou USBtinyISP** | Se branche directement sur le connecteur, sans rien préparer |
| **ESP32** | Dépannage : c'est ce que j'ai utilisé, faute d'Arduino adapté sous la main |

Dans tous les cas : cavalier sur **PROG**, câble de la Lunii **débranché**. Le détail est dans le [guide de programmation](docs/2_programming.md).

## ⚠️ À lire avant de commencer

- La Lunii contient une **batterie au lithium**. Débranchez-la, ainsi que l'USB, avant de souder ou de toucher aux fils.
- Ne branchez **jamais** le + de la batterie sur la broche 3V de la carte.
- Ne reliez **jamais** les broches 1 et 3 de JP1 entre elles.
- L'opération demande de dessouder la molette et de limer 2 encoches dans la façade. Elle est difficilement réversible.
- Le module a été essayé sur **une seule Lunii V2**. Vérifiez que la carte de la vôtre est identique aux photos.

Vous réalisez cette modification à vos risques. Ce projet n'est pas lié à la société Lunii.

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| [`docs/`](docs) | Les guides, le manuel de montage et la nomenclature |
| [`electronics/`](electronics) | La carte (KiCad), le schéma et les fichiers de fabrication |
| [`firmware/`](firmware) | Le programme de la puce, et celui qui transforme un ESP32 en programmateur |
| [`3d_printing/`](3d_printing) | Les pièces à imprimer, le plateau Bambu Studio et le modèle 3D |
| [`photos/`](photos) | Le projet en images, de la carte nue au résultat |

## En images

| | |
|---|---|
| ![Carte](photos/03_board_with_cable.jpg) | ![Pièces imprimées](photos/09_printed_parts.jpg) |
| La carte et son câble | Les pièces imprimées |
| ![Carte dans le corps](photos/10_board_in_body.jpg) | ![Module fermé](photos/11_closed_module.jpg) |
| La carte vissée dans le corps | Le module fermé |
| ![Premier essai](photos/08_first_test.jpg) | ![Module relié](photos/12_module_connected.jpg) |
| Le premier essai, boîtier ouvert | Le module relié, avant fermeture |

## Licence

[CC BY-NC-SA 4.0](LICENSE.md) : réutilisation et modification libres, sans usage commercial, en citant l'auteur et en gardant la même licence.
