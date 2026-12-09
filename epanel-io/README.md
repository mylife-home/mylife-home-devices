# ePanel IO

## Besoin

- 20 IO au moins
- mettre un Switch ou jumper pour relier les phases et neutres de 2 entrées sorties voisines (pour pouvoir relier ensemble ceux qui viennent du même disjoncteur)

- IO / disjoncteurs:
  - R1: 7 + 3 extension + escalier
  - RDC: 5 + porche
  - Dehors: terrasse (vers spa)

## Design

- Rpi pico: 2 modules with 10 I/O each with io port0 = Zc + power supply
- Rpi pico + esp : jumper pour alim séparée => permet live debug usb + reboot ?
- Borniers "détachables" ?
- Noter sur le silkscreen a quoi correspondent les borniers/pin headers/jumpers
- Grouper les IO 4 par 4 (1 phase et 1 neutre pour 4 IO) => 4 + 4 + 2 par RPI

### Materiel

- Boîtier : https://fr.rs-online.com/web/p/boitiers-rail-din/7495837
- Borniers :
  - 2 contacts : https://fr.rs-online.com/web/p/borniers-pour-circuits-imprimes/1444286
  - 3 contacts : https://fr.rs-online.com/web/p/borniers-pour-circuits-imprimes/1444293

---

- Découpage IO:
  - R1: 11     => 4 + 4 + 4
  - RDC: 6     => 4 + 2
  - Dehors: 1  => 2
=> 2x 4+4+2 OK

### ePanel (common with energy monitor)

- i2c bus
- Connexion i2c + power
- master controler olimex esp32 dans le tableau electrique

## V1.1

### Wiring

- IO de gauche à droite : 0,1,2,3, 8,9, 4,5,6,7
- ZC sur 8,9
- Vue 3D de la carte bottom, orientation identique à celle de la v1

![](v1.1/wiring.png)

### Top

![](v1.1/schematic-top.png)
![](v1.1/schematic-top-input.png)
![](v1.1/schematic-top-output.png)

### Bottom

![](v1.1/schematic-bottom.png)

### Commande, 2 boîtiers

- JLCPCB `v1.1/bottom/order/` : 5 PCB, 2 assemblés
- JLCPCB `v1.1/top/order/` : 5 PCB, 2 assemblés
- Farnell 2671264 : 8 bases 5 voies
- Farnell 3705470 : 8 fiches 5 voies
- Farnell 2671262 : 4 bases 3 voies
- Farnell 3705456 : 4 fiches 3 voies
- Farnell 3954264 : 2 CNMB/6V/KIT (RS 7495840 : 2 CNMB/6V/KIT)

### Materiel :

- Boitier aéré :
  - CNMB/6V/2 https://fr.rs-online.com/web/p/boitiers-rail-din/7495913
  - CNMB/6V/KIT https://fr.rs-online.com/web/p/boitiers-rail-din/7495840
  - V = aéré des deux côtés, /2 = ouvertures borniers des deux côtés
  - Position horizontale A = 86.5 x 103 mm, soit exactement le contour actuel : la carte ne peut pas grandir
  - Hauteur libre au-dessus de la carte A : 30.1 mm (corps bornier 8.6 mm, fiche enfichée 15 mm)
- MOSFET : C693297 (VBsemi, IRF830 rebadgé, plusieurs morts à la livraison) -> C3288152
  (Vishay IRF830STRLPBF), même TO-263, aucun changement de PCB
- Borniers enfichables :
  - Bornier 3 voies : https://fr.farnell.com/phoenix-contact/1792252/fiche-male-90deg-ci-3v-5-08mm/dp/3705456
  - Base 3 voies : https://fr.farnell.com/en-FR/phoenix-contact/mstb-2-5-3-g-5-08/terminal-block-header-3pos-r-a/dp/2671262
  - Bornier 5 voies : https://fr.farnell.com/phoenix-contact/1792278/fiche-male-90deg-ci-5v-5-08mm/dp/3705470
  - Base 5 voies : https://fr.farnell.com/phoenix-contact/1759046/bornier-header-5-voies-90-traversant/dp/2671264

### Modifications électriques

Chauffe de juillet 2025 : valeurs uniquement, PCB et firmware inchangés.

- R1 : 10KΩ -> 56KΩ (pull-up ZC), dissipation négligeable dans les deux cas
- R2, R3 : 33KΩ -> 100KΩ (pont secteur ZC), 0.40W -> 0.13W chacune
- R9, R10 et équivalents, 10 sorties : 33KΩ -> 47KΩ (alim de grille), 0.20W -> 0.14W chacune
- R8 gardé à 22KΩ : il décharge la grille, l'augmenter allongerait le passage en zone linéaire du MOSFET (Q3/Q4 et Q5/Q6 déjà morts une fois)
- Entrées inchangées : boutons poussoirs donc ouvertes presque tout le temps, pas de chauffe permanente, et baisser leur courant les rendrait 3x plus sensibles aux fuites (voyant néon, long câble)

Dissipation permanente ~4.8W -> ~3.1W, point le plus chaud divisé par 3.

### Observations V1 19 Juillet 2025 sur V1

**Très chauds :**
- R2 - R3
- U2

**Chauds (tout le haut) :**
- U4 R7 et toute la ligne
- R36 diode 1N4007 et toute la ligne

<img src="v1/pictures/heat-2025-top.jpg" width="300">
<img src="v1/pictures/heat-2025-bottom.jpg" width="300">


## V1

_Mise en service : 8 OCT 2022_

### Wiring

IO from left to right:  
0,1,2,3, 8,9, 4,5,6,7  
_ZC sur 8,9_

![](v1/wiring.png)

### Top

![](v1/schematic-top.png)
![](v1/schematic-top-input.png)
![](v1/schematic-top-output.png)

### Bottom

![](v1/schematic-bottom.png)

### Images

#### Fabrication

<img src="v1/pictures/emballage.jpg" width="300">
<img src="v1/pictures/ensemble1.jpg" width="300">
<img src="v1/pictures/ensemble2.jpg" width="300">
<img src="v1/pictures/fini1.jpg" width="300">
<img src="v1/pictures/fini2.jpg" width="300">

- enlever les renforts au milieu a la pince + finition dremel
- raboter les cales pour la carte superieure au dremel
- souder les pin headers
- souder les borniers
- couper a la pince les pins qui depassent des soudures de borniers qui empechent de fermer le boitier correctement

<img src="v1/pictures/fini-avec-fix.jpg" width="300">

_Après fix (Q3/Q4 et Q5/Q6 etaient morts)_


#### Installation

<img src="v1/pictures/avant1.jpg" width="300">
<img src="v1/pictures/avant2.jpg" width="300">

_Ancienne domotique_

<img src="v1/pictures/apres1.jpg" width="300">
<img src="v1/pictures/apres2.jpg" width="300">

_Nouvelle domotique_

## Prototype-1

![](prototype-1/schematic.png)

### Tests

- Code:
  - https://github.com/vincent-tr/pico-experiments/tree/main/zc
  - https://github.com/vincent-tr/pico-experiments/tree/main/triac
  - https://github.com/vincent-tr/pico-experiments/tree/main/mosfet
- Images:
  <br/>
  <img src="prototype-1/pictures/zc.jpg" width="300">
  <img src="prototype-1/pictures/triac.jpg" width="300">
  <img src="prototype-1/pictures/mosfet.jpg" width="300">

### Observations

- Trous pour borniers trop gros
- Triac:
  - fait clignoter un spot led 10w en OFF
  - fait un leger bruit sur passage de OFF a ON
  - dimming: fait un bourdonnement marqué avec spot 35W (testé à 50/255 et 150/255)
- Mosfet:
  - fait clignoter un spot led 10w en OFF
  - avec resistances 100k en // de la charge, pareil
  - avec spot 35W, R5 brule
  - après avoir changé alim par HLK-PM12, c'est OK!


## Prototype-2

![](prototype-2/schematic.png)

### Tests
- Code:
  - https://github.com/vincent-tr/pico-experiments/tree/main/mosfet
- Images:
  <br/>
  <img src="prototype-2/pictures/top.jpg" width="300">
  <img src="prototype-2/pictures/side.jpg" width="300">
  <img src="prototype-2/pictures/connected.jpg" width="300">
  <img src="prototype-2/pictures/epanel.jpg" width="300">

### Observations

- Montage faux : j'ai dessoudé la diode D3 et connecté son anode au neutral
- Anoter les IO (dominos/pin headers) sinon c'est difficile a retrouver après
- La taille du PCB correspond parfaitement au boitier DIN : CNMB/4/kit
- Montage fonctionne avec spot 35w + sport réel salon (mais pas avec spot test 10w, que on/off, non dimmable?)
- Pas de chauffe
- pico "RUN" pin si utilisé sur breadboard doit être relié au VCC, sinon le laisser dangling peut causer des reboot intempestifs

## Prototype-3

![](prototype-3/schematic.png)

### Tests

- Images:
  <br/>
  <img src="prototype-3/pictures/panel.jpg" width="300">

## Notes

### Mosfet dimmer schematics

- [Prototype1 (does not work)](mosfet-dimmer.png)
- https://electronics.stackexchange.com/questions/557763/trailing-edge-dimmer-circuit-limitations
- https://sound-au.com/project157.htm
- https://electronics.stackexchange.com/questions/277884/problems-with-a-back-to-back-mosfet-dimmer-for-230vac
- IRF740 -> 10A

### 220v current sensor (input)

- https://arduino.stackexchange.com/questions/37044/127v-220v-ac-sensor-whats-the-role-of-this-particular-resistor
- https://smartsolutions4home.com/detecting-mains-voltage-with-microcontroller/
- https://bytesofgigabytes.com/embedded/sensing-ac-voltage-using-microcontroller/
- Zc : https://electronics.stackexchange.com/questions/215094/how-to-test-if-zero-crossing-is-working
