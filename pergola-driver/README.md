# Pergola Driver

Teleco control unit fitted in the Biossun pergola, and what it exposes.

## Board

- `TVPRL868BIO04 v.5.5 base 36-24`, Teleco Automation OEM variant for Biossun
- 868.30 MHz 2-FSK, rolling code, not io-homecontrol: the KLF200 cannot adopt it
- Closest public manuals, different numbering and no wired inputs: [TVPLA868CC2](https://www.telecoautomation.com/wp-content/uploads/T697.03_EN-TVPLA868CC2ENx.pdf), [TVPLAxxxCC2S-BS](https://www.telecoautomation.com/wp-content/uploads/T1029.01_EN_TVPLAxxxCC2S-BS.pdf)
- Frame and rolling-code analysis, seed not published: [trois-six/radio-teleco](https://github.com/trois-six/radio-teleco)

## Pinout

Read off the silkscreen.

```
1-2    15 Vdc supply (pink +, blue -)
3-4    battery (not fitted)
5-6    motor M1 (wired)
7-8    motor M2 (wired)
9-11   rain sensor: 9 blue N.O., 10 yellow gnd, 11 white +12 V
12     gnd
13     open     <- free
14     close    <- free
15     gnd
16     wind (ANEM4 anemometer)
17-18  aerial RF, aerial gnd
19-22  encoder, 4-pin header
```

## Commands

- 13 and 14 are dry contacts to gnd at 12 and are unwired: driving the roof needs no RF
- Pulse or hold, input voltage and alarm lockout all unverified on this board
- Sibling DIPs: 1-2-3 wind threshold, 4-5 motor control mode, 6 current threshold
- Two motor configurations, synchronised (one surface) or independent; L3 blue lit = synchronised
- Independent mode addresses motors by radio channel (P1 memorises a transmitter to M1, P2 to M2), so the single wired pair likely cannot select one
- One encoder for two motors implies synchronised, so this box is one roof area and the second area has its own board

## Encoder

- Quadrature on the motor shaft: supply, gnd, A, B; edges give angle, A/B phase gives direction
- Needed for the 0/33/66/100 % presets and the wind tilt to 33 %, which limit switches cannot reach
- L1 flashes during movement with encoder communication
- Nothing reports back on the terminal strip; a high-impedance tap on A/B would give real position, relative unless calibrated against the end stops

## Alarms

- Rain closes the slats fully, wind tilts them to 33 %
- Roughly 4 minutes of hold-to-run commands only after an alarm clears
- Both sensors are wired to this board, so weather protection is already in hardware

## Images

<div align="center">
  <img src="PXL_20260726_162650811.jpg" alt="Pergola driver view 1" width="320" />
  <img src="PXL_20260726_162654893.jpg" alt="Pergola driver view 2" width="320" />
  <img src="PXL_20260726_162659022.jpg" alt="Pergola driver view 3" width="320" />
</div>

<div align="center">
  <img src="PXL_20260726_162705071.jpg" alt="Pergola driver view 4" width="320" />
  <img src="PXL_20260726_162719811.jpg" alt="Pergola driver view 5" width="320" />
  <img src="PXL_20260726_162802156.jpg" alt="Pergola driver view 6" width="320" />
</div>

<div align="center">
  <img src="PXL_20260726_162905941.jpg" alt="Pergola driver view 7" width="320" />
</div>
