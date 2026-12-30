/*
 * Lunii V2 : remplace la molette (commutateur BCD 10 positions) par 2 boutons.
 * Cible : ATtiny84A, horloge interne 1 MHz (réglage d'usine), alimenté en 3,3 V.
 *
 *                  ATtiny84A (vu de dessus)
 *            3,3V  1 |*    | 14  GND
 *   (PB0) SUIVANT  2 |     | 13  ligne 1 (PA0) -> R19/C32
 *   (PB1) PRECED.  3 |     | 12  ligne 2 (PA1) -> R20/C33
 *           RESET  4 |     | 11  ligne 4 (PA2) -> R80/C72
 *                  5 |     | 10  ligne 8 (PA3) -> R81/C73
 *            MOSI  7 |     |  9  SCK           (MISO = 8)
 *
 * Boutons : entre la broche et GND (pull-up internes).
 * Sorties en drain ouvert : bit à 1 = ligne à la masse, bit à 0 = ligne
 * relâchée (la Lunii la tire à 3,3 V). Une ligne n'est jamais forcée à 3,3 V.
 */
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/sleep.h>
#include <util/delay.h>

#if !defined(__AVR_ATtiny84__) && !defined(__AVR_ATtiny84A__)
#error "Choisir une carte ATtiny84 (ATTinyCore)"
#endif

// --- Réglages ---
const uint8_t  PERIODE_MS      = 5;    // période de lecture des boutons
const uint8_t  ANTI_REBOND_MS  = 25;   // état stable exigé
const uint16_t APPUI_LONG_MS   = 700;  // délai avant défilement
const uint16_t REPETITION_MS   = 400;  // intervalle entre deux crans
const uint8_t  MAX_REPETITIONS = 30;   // bouton coincé : arrêt après 3 tours

const uint8_t SUIVANT   = _BV(PB0);
const uint8_t PRECEDENT = _BV(PB1);
const uint8_t BOUTONS   = SUIVANT | PRECEDENT;
const uint8_t LIGNES    = 0x0F;        // PA0..PA3

uint8_t position = 0;                  // 0 à 9, comme la molette

ISR(PCINT1_vect) {}                    // sert uniquement à réveiller la puce

static uint8_t lireBoutons() {         // bit à 1 = bouton appuyé
  return ~PINB & BOUTONS;
}

static void avancer(uint8_t bouton) {
  if (bouton == SUIVANT)        position = (position >= 9) ? 0 : position + 1;
  else if (bouton == PRECEDENT) position = (position == 0 || position > 9) ? 9 : position - 1;
  else return;                         // aucun bouton, ou les deux : ignoré
  // Une seule écriture : les 4 lignes changent en même temps.
  DDRA = (DDRA & ~LIGNES) | position;
}

// Dort tant que les boutons restent dans l'état attendu.
static void dormir(uint8_t attendu) {
  cli();
  if (lireBoutons() == attendu) {
    sleep_enable();
    sei();
    sleep_cpu();                       // réveil par tout changement de bouton
    sleep_disable();
  }
  sei();
}

void setup() {
  PORTA = 0xF0;                        // lignes : niveau bas ; PA4-PA7 libres : pull-up
  DDRA  = 0;                           // position 0 : tout relâché
  DDRB  &= ~(BOUTONS | _BV(PB2));
  PORTB |= BOUTONS | _BV(PB2);         // pull-up des boutons et de PB2, libre
  ADCSRA = 0;                          // ADC coupé (consommation)
  PCMSK1 = _BV(PCINT8) | _BV(PCINT9);
  GIMSK |= _BV(PCIE1);
  set_sleep_mode(SLEEP_MODE_PWR_DOWN);
}

void loop() {
  static uint8_t  brut = 0, stable = 0;
  static uint8_t  dureeStable = 0;     // en ms, plafonnée
  static uint16_t attente = 0;         // ms avant la prochaine répétition
  static uint8_t  repetitions = 0;

  uint8_t lu = lireBoutons();
  if (lu != brut) {
    brut = lu;
    dureeStable = 0;
  } else if (dureeStable < ANTI_REBOND_MS) {
    dureeStable += PERIODE_MS;
  }

  if (dureeStable >= ANTI_REBOND_MS) {
    if (brut != stable) {
      uint8_t avant = stable;
      stable = brut;
      if (avant == 0) avancer(stable); // compte à l'appui, pas au relâchement
      attente = APPUI_LONG_MS;
      repetitions = 0;
    } else if (stable) {
      if (repetitions >= MAX_REPETITIONS) {
        dormir(stable);                // bouton coincé : veille jusqu'au relâchement
      } else if (attente > PERIODE_MS) {
        attente -= PERIODE_MS;
      } else {
        avancer(stable);
        attente = REPETITION_MS;
        repetitions++;
      }
    } else {
      dormir(0);
    }
  }
  _delay_ms(PERIODE_MS);
}
