# Reset box

## Besoin

- Couper l'alimentation d'un appareil quelques instants pour le redémarrer
- Prise d'entrée et de sortie directement sur le boîtier, pas de câble

## Choix techniques

- Board ESP32 1 relais alimentée en 230V : https://fr.aliexpress.com/item/1005004099215436.html
  - sérigraphie dessous : `ESP32_Relay_AC X1 (303E32AC110)`
  - ESP32-WROOM-32E, flash 4 Mo
  - alim à découpage intégrée AC 90-250V
  - ~83 x 48 mm, hauteur 20-25 mm
  - trous Ø3 mm, entraxe 74 x 39 mm
  - relais SRD-05VDC-SL-C : 10A 250VAC, 10A 30VDC
  - borniers : 2 voies alim secteur, 3 voies relais COM/NO/NC
  - LED alim, LED relais, 1 LED programmable
  - tous les GPIO sortis sur 2 rangées de 2 x 10 broches + header UART (5V, TX, RX, IO0, GND, GND)
  - pas d'USB : flash UART avec boutons EN/IO0, secteur débranché
  - pinout (communauté, 303E32AC111 v1.1) : relais GPIO16, LED GPIO23, bouton IO0 GPIO0
    - https://devices.esphome.io/devices/ESP32-Relay-X1
    - https://gist.github.com/vladyspavlov/08595cece2968f9e3f9e666c620323e0

<img src="pictures/board/top.jpg" width="300">
<img src="pictures/board/bottom.jpg" width="300">
- Charge sur le contact NC du relais : passant au repos, ouvert le temps du reset
- ESPHome : `restore_mode: ALWAYS_OFF` + bouton qui pulse le relais
- 10A max (entrée C14 + relais)

## Design

- Boîtier Hammond 1554K2GY 160 x 90 x 90.5 mm : https://fr.rs-online.com/web/p/boitiers-pour-usage-general/2306471
  - intérieur 152 x 78 x 84.5 mm, parois 3 mm, couvercle 2.5 mm
- Entrée C14 Bulgin PX0580/TERM, bornes à vis : https://fr.rs-online.com/web/p/connecteurs-iec/2836481
  - découpe 27.4 x 19.8 mm, coins R5
  - 2 trous Ø3.4 mm entraxe 40 mm, vis M3 x 12 + écrous
  - face droite, en bas
- Sortie prise 2P+T saillie Schneider Alréa ALB62273P, IP20 : https://fr.rs-online.com/web/p/prises-electriques/2768750
  - vissée sur le couvercle, M4 x 16 + écrous
  - fils par un trou Ø20 mm dans le couvercle
  - bornes automatiques : fil rigide H07V-U 1.5 mm²
  - ~15 cm de mou sur les fils pour ouvrir le couvercle
- Supports PCB adhésifs à clipser Essentra LCBSBM-9-01A2-RT, trou 3.18 mm : https://fr.rs-online.com/web/p/supports-pcb/7214726
- Board au fond côté gauche, Wagos entre la board et l'entrée

## Câblage

- Wago L : entrée L + board L + relais COM
- Relais NC -> prise L
- Wago N : entrée N + board N + prise N
- Terre : entrée -> prise en direct
