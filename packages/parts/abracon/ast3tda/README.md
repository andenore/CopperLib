# ast3tda

Import `github.com/andenore/CopperLib/packages/parts/abracon/ast3tda`.
Exports: `AST3TDA_0000_T5`.

- `AST3TDA_0000_T5`: Abracon AST3TDA-0000-T5, a 38.4 MHz voltage-controlled TCXO
  with HCMOS output, +/-0.28 ppm over -40 to +85 C, 3.3 V, 7.0 x 5.0 x 2.2 mm
  ceramic SMD, 500 per reel. Source: [AST3TDA-0000-T data sheet, revised 03-14-22](https://abracon.com/datasheets/AST3TDA-0000.pdf),
  p1 maximum ratings and electrical specifications, p2 continued, p4 mechanical
  dimensions, solder pads and pin functions.

Pins: `VC` 1, `GND` 2, `OUT` 3, `VDD` 4. The package also has four no-connect
terminals D1-D4 at the edge midpoints; the recommended solder-pad layout gives
them no land, so they are not part pins and the footprint has no pads for them.

`footprints/Abracon_AST3TDA_7.0x5.0mm.kicad_mod` follows the p4 solder-pad
layout: four 1.5 x 1.2 mm pads on 5.08 x 4.2 mm centres, pin 1 lower left in
top view and counter-clockwise. KiCad's 7.0 x 5.0 mm 4-pin oscillator lands use
larger pads, so none matches. No 3D model is bound; the generated body uses the
2.2 mm height.

## Why this oscillator

The bladeRF 2.0 micro uses a SiTime SiT5000 38.4 MHz LVCMOS VCTCXO. SiTime's
SiT5000 page marks it Not Recommended for New Designs (checked 2026-12-03). The
replacement must stay orderable, LVCMOS or clipped sine, +/-0.5 ppm or better,
2.8-3.3 V, with a control pin. This part is the only 38.4 MHz VCTCXO with an
LVCMOS-class output that Mouser Europe showed in stock (483 pieces, 2026-12-03),
and its HCMOS output meets the Si53304's specified single-ended LVCMOS input.
The candidates set aside are recorded in `evidence/source.json` under
`selection`: Abracon AVTX-14 (in stock, but clipped sine at 0.8 V p-p, which
the Si5330x data sheet does not specify as an input), SiTime SiT5156 VCTCXO
variants (orderable only as non-stocked 250-piece reels, 10 weeks) and an Epson
TG2520SMN listed as a VCTCXO whose suffix is the no-Vc TCXO.

## Board obligations

- VDD 3.13 V to 3.45 V (3.3 V typical; maximum rating -0.5 V to 6 V), 15 mA
  maximum. The data sheet gives no decoupling value; place a local bypass
  capacitor at VDD (board choice). The original's 3.0 V rail is too low.
- `VC`: 0 V to 3.3 V, centre 1.65 V, positive slope, >= 10 kohm, 6 kHz
  modulation bandwidth, absolute pull range +/-5 ppm, linearity <= 10 %.
  Maximum rating is 0 V to 3.3 V: whatever drives VC (AD5621 powered from
  3.3 V, ADF4002 charge pump with VP = 3.3 V, or a summing network) must never
  exceed 3.3 V. The data sheet says nothing about an open VC; as a library
  recommendation, give it a defined voltage (centre 1.65 V) at all times.
- `OUT`: HCMOS, VOH >= 2.97 V, VOL <= 0.4 V at 3.3 V into 10 pF, 45-55 % duty,
  rise/fall <= 10 ns. Drive one 10 pF-class load through a series resistor;
  fan out through a buffer. 70 fs typical / 100 fs maximum phase jitter
  (12 kHz to 20 MHz).
- Start-up time is printed as 2 s typical, 3 s maximum (p1); allow for it
  before locking or trimming.
- No enable/standby pin.

## Open points

- Stock was seen only at Mouser Europe; DigiKey served a bot challenge and was
  not checked, and Farnell UK did not list the part.
- The land pattern needs assembly review.

Compact facts and source hashes are in `evidence/source.json`; the PDFs are in
the ignored `cache/sdr-clock/`.
