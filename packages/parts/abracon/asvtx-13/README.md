# asvtx-13

Import `github.com/andenore/CopperLib/packages/parts/abracon/asvtx-13`.
Exports: `ASVTX_13_D_38_400MHZ_I05_T`.

- `ASVTX_13_D_38_400MHZ_I05_T`: Abracon ASVTX-13-D-38.400MHZ-I05-T, a 38.4 MHz
  voltage-controlled TCXO with clipped-sine output, 2.0 x 1.6 x 0.8 mm ceramic
  SMD. Source: [ASVTX-13/ASTX-13 data sheet, revised 01.27.2017](https://abracon.com/Oscillators/ASVTX13.pdf)
  (SHA-256 `3546c4b09e7389b589b5d0915bce633f5342583656953481fbd62eb202945bab`).

**End of life.** Every page of the data sheet carries an EOL stamp, and on
2026-12-03 Abracon's site search returned no part-number listing for ASVTX-13
or this MPN (only the data sheet, an image and login-only drawings). Confirm
orderability before designing it in.

Ordering code (p2): `D` = Vdd 3.3 V +/-5 %; `38.400MHZ` = frequency; `I05` =
+/-0.5 ppm over -40 to +85 C (Table 1); `T` = 1000 pieces per reel.

| Pin | Name | p3 pin connection |
| --- | --- | --- |
| 1 | `VCON` | Vcon |
| 2 | `GND` | GND |
| 3 | `OUT` | Output |
| 4 | `VDD` | Vcc (supply, Vdd in the p1/p2 tables) |

Pin 1 is lower left in the p3 top view (pin-1 dot), then counter-clockwise.

`footprints/Abracon_ASVTX-13_2.0x1.6mm.kicad_mod` follows the p3 recommended
land pattern: four 0.6 x 0.8 mm lands, 1.2 mm between columns and 0.4 mm
between rows (centres +/-0.9 x +/-0.6 mm). KiCad's 2.0 x 1.6 mm 4-pad crystal
and oscillator footprints use larger pads at tighter centres, so none matches.
Height 0.8 mm maximum (p3 side view). No 3D model is bound.

## Facts (page references to the 01.27.2017 sheet)

- Supply, option D: 3.135 V min, 3.3 V typ, 3.465 V max (p1). Supply current
  2.0 mA max at 38.4 MHz, -30 to +85 C (p1). No absolute maximum ratings are
  given anywhere in the sheet.
- Stability: +/-0.5 ppm over -40 to +85 C for I05 (p2 Table 1); +/-2.0 ppm
  tolerance at +25 C, Vcon = 1.4 V, after two reflows; +/-0.2 ppm for Vdd
  +/-5 % and for load +/-10 %; +/-1.0 ppm first-year aging (p1). The p1 table
  prints operating temperature -30 to +75 C, which conflicts with option I.
- Control voltage at Vdd = 3.3 V: 0.5 V min, 1.5 V typ, 2.5 V max (p1).
  Positive slope; pull at Vcon min -5.5 to -9.5 ppm, at Vcon max +5.5 to
  +9.5 ppm (p2). The slope in ppm/V, the Vcon input impedance and any Vcon
  maximum rating are not given.
- Output: clipped sine, 0.8 V p-p min into 10 kohm // 10 pF, harmonics
  -5 dBc max (p2).
- Start-up: 3.0 ms max to 90 % Vp-p and +/-0.5 ppm (p1).
- Phase noise maximum (p2): -80 dBc/Hz at 10 Hz, -105 at 100 Hz, -130 at 1 kHz,
  -144 at 10 kHz and 100 kHz.

## Board obligations

- VDD 3.135-3.465 V with a 0.01 uF bypass capacitor between pin 2 and pin 4
  (p3 note; mark it `role = decoupling; decouples = "Y.VDD";`).
- OUT through a series 0.01 uF AC-coupling capacitor (p3 note and test
  circuit, "for optimal performance"). The DC level of OUT is not specified, so
  the load must set its own bias (for example a self-biased SN74LVC1GU04).
  Keep the load near 10 kohm // 10 pF.
- VCON within 0.5-2.5 V. With no stated maximum rating, keep the driver's
  output range inside 0 V to Vdd and never above the supply; give VCON a
  defined voltage (1.5 V typical) at all times.
- No enable pin. Allow 3 ms start-up before locking.

## Open points

- EOL: find a current orderable equivalent before production.
- Absolute maxima, Vcon impedance and tuning slope are unresolved.
- The land pattern needs assembly review.

Compact facts are in `evidence/source.json`; the PDF is in the ignored
`cache/sdr-clock/pdf/ASVTX13.pdf`.
