# 2. Programmer la puce

[← 1. Carte électronique](1_circuit_board.md) · Suite : [3. Câblage de la Lunii →](3_lunii_wiring.md)

La puce est un ATtiny84A. Elle se programme par le connecteur **J3**, au brochage **AVR ISP 6 broches standard**. Trois méthodes au choix :

| Méthode | Alimentation de la carte | Pour qui |
|---|---|---|
| [A. Arduino Uno ou Nano](#a-avec-un-arduino-uno-ou-nano) | 5 V | La méthode classique |
| [B. USBasp ou USBtinyISP](#b-avec-un-usbasp-ou-un-usbtinyisp) | 5 V | Si vous avez un vrai programmateur AVR |
| [C. ESP32](#c-avec-un-esp32) | **3,3 V uniquement** | Dépannage, faute d'Arduino adapté |

Seule la méthode C a été utilisée pour ce projet. Les méthodes A et B sont les méthodes habituelles pour cette puce, mais je ne les ai pas essayées sur cette carte.

## Avant de brancher

- Installez **ATTinyCore** dans l'IDE Arduino.
- Mettez le cavalier de la carte sur **PROG**.
- ⚠️ **Débranchez le câble de la Lunii (J1).** La Lunii fonctionne en 3,3 V, elle ne doit jamais être reliée pendant une programmation.

J3 vu de dessus, JP1 en haut et J3 en bas. La broche 1 a une pastille carrée, visible dessous.

```
 2  4  6      VCC   MOSI  GND
 1  3  5      MISO  SCK   RESET
```

## A. Avec un Arduino Uno ou Nano

**Préparer l'Arduino (une seule fois)**

1. Branchez l'Arduino seul, sans la carte.
2. Ouvrez **Fichier > Exemples > 11.ArduinoISP > ArduinoISP**.
3. Choisissez votre Arduino et son port, puis **Téléverser**.

**Brancher**, Arduino débranché de l'USB :

| Arduino Uno / Nano | J3 | Signal |
|---|---|---|
| D12 | 1 | MISO |
| 5V | 2 | Alimentation |
| D13 | 3 | SCK |
| D11 | 4 | MOSI |
| D10 | 5 | RESET |
| GND | 6 | GND |

Si la programmation échoue avec une erreur de synchronisation, ajoutez un condensateur de 10 µF entre RESET (+) et GND (-) **de l'Arduino**, après y avoir téléversé ArduinoISP. Il empêche l'Arduino de redémarrer.

Programmateur à choisir dans l'IDE : **Arduino as ISP**, avec le port de l'Arduino.

Passez ensuite à [Programmer la carte](#programmer-la-carte).

## B. Avec un USBasp ou un USBtinyISP

1. Reliez la prise ISP 6 broches du programmateur à J3, **broche 1 sur broche 1**. J3 n'a pas de détrompeur : vérifiez le sens. Un USBasp à prise 10 broches demande un adaptateur 10 vers 6.
2. La carte doit être alimentée par le programmateur. Certains ont un cavalier pour cela.
3. Choisissez le programmateur dans l'IDE. Aucun port n'est nécessaire.

| Programmateur | Nom dans l'IDE |
|---|---|
| USBasp | USBasp (ATTinyCore) |
| USBtinyISP | USBtinyISP (ATTinyCore) SLOW, for new or 1 MHz parts |

La puce tourne à 1 MHz : la programmation doit être lente. Si un USBasp ne la détecte pas, fermez son cavalier « Slow SCK ».

Passez ensuite à [Programmer la carte](#programmer-la-carte).

## C. Avec un ESP32

Un ESP32-DevKitC V4 (WROVER ou WROOM) peut remplacer l'Arduino, avec le programme fourni.

**Préparer l'ESP32 (une seule fois)**

1. Installez le support des cartes ESP32 dans l'IDE Arduino, puis branchez l'ESP32 seul, sans la carte.
2. Ouvrez [`firmware/esp32_flasher/esp32_flasher.ino`](../firmware/esp32_flasher/esp32_flasher.ino).
3. Choisissez la carte **ESP32 Wrover Module** (ou celle qui correspond à votre ESP32) et son port, puis **Téléverser**.

N'utilisez pas l'exemple « ArduinoISP » d'origine sur un ESP32 : ses broches 7 à 10 sont réservées à la mémoire de l'ESP32.

**Brancher**, ESP32 débranché de l'USB :

![Câblage pour programmer](images/flashing_wiring.jpg)

| ESP32 | J3 | Signal |
|---|---|---|
| GPIO19 | 1 | MISO |
| **3V3** | 2 | Alimentation |
| GPIO18 | 3 | SCK |
| GPIO23 | 4 | MOSI |
| GPIO22 | 5 | RESET |
| GND | 6 | GND |

⚠️ **3V3 et jamais 5V** : en 5 V, la carte renverrait du 5 V dans l'ESP32, qui ne le supporte pas.

Programmateur à choisir dans l'IDE : **Arduino as ISP**, avec le port de l'ESP32.

## Programmer la carte

1. Rebranchez l'USB et ouvrez [`firmware/lunii_buttons/lunii_buttons.ino`](../firmware/lunii_buttons/lunii_buttons.ino).
2. Dans le menu **Outils** :

   | Réglage | Valeur |
   |---|---|
   | Carte | ATtiny24/44/84(a) (No bootloader) |
   | Puce | ATtiny84(a) |
   | Horloge | 1 MHz (internal) |
   | B.O.D. | Enabled (1.8v) |
   | Port | Celui de l'Arduino ou de l'ESP32 (aucun avec un USBasp ou USBtinyISP) |
   | Programmateur | Selon la méthode choisie |

3. **Outils > Graver la séquence d'initialisation**, une seule fois par carte.
4. **Croquis > Téléverser avec un programmateur**. Surtout pas « Téléverser » tout court : cela effacerait le programme de l'Arduino ou de l'ESP32.

## Tester la carte seule

Gardez la carte alimentée par le programmateur, cavalier sur **PROG**, Lunii non reliée. Avec un ohmmètre, pointe noire sur G et pointe rouge sur le trou à tester : une ligne active donne environ 330 à 400 Ω, une ligne au repos une valeur très élevée.

| Appuis sur le bouton droit | Lignes actives |
|---|---|
| 0 (à la mise sous tension) | aucune |
| 1 | 1 |
| 2 | 2 |
| 3 | 1 et 2 |
| 4 | 4 |
| 5 | 1 et 4 |
| 6 | 2 et 4 |
| 7 | 1, 2 et 4 |
| 8 | 8 |
| 9 | 1 et 8 |
| 10 | aucune |

Le bouton gauche parcourt la liste à l'envers.

Pour finir, débranchez l'USB, puis les fils, et remettez le cavalier sur **RUN**.

Pour reprogrammer une carte déjà en place : Lunii éteinte, USB et câble du module débranchés.
