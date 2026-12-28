# ty

Import `github.com/andenore/CopperLib/packages/parts/taitien/ty`.
Exports: `TYEAACSANF_38_400000`.

- `TYEAACSANF_38_400000`: Taitien TYEAACSANF-38.400000, a 38.4 MHz
  voltage-controlled TCXO with clipped-sine output, 2.5 x 2.0 x 0.8 mm ceramic
  SMD. Source: [XO-0081 rev. 12, 06/2023](https://www.taitien.com/wp-content/uploads/2015/12/XO-0081_TY.pdf)
  (SHA-256 `549b45a0845a86e96c77ad6bf8d94224319c8e4f93caf7beecd0e1e960301326`).

Pins, top view, counter-clockwise from lower left: `VCON` 1, `GND` 2, `OUT` 3,
`VDD` 4. `footprints/Taitien_TY_2.5x2.0mm.kicad_mod` follows the sheet's solder
pad layout: four 0.80 x 0.90 mm lands on 2.05 x 1.45 mm centres.

## Facts

- Supply 2.66 to 3.465 V, 2.0 mA max above 26 MHz.
- +/-0.5 ppm over **-20 to +70 C**, by the distributor's listing: the sheet does
  not explain the ordering code. Also +/-2.0 ppm at 25 C, +/-0.2 ppm each for
  supply and load, +/-1.0 ppm first-year ageing.
- Control voltage 0.5 to 2.5 V, pulling range at least +/-5 ppm, input impedance
  at least 500 kohm.
- Output 0.8 V p-p min into 10 kohm // 10 pF. Start-up 2 ms max.
- Phase noise at 19.2 MHz: -115 dBc/Hz at 100 Hz, -135 at 1 kHz, -148 at 10 kHz.

## Board obligations

- 0.1 uF between VDD and GND, as close as possible
  (`role = decoupling; decouples = "Y.VDD";`).
- Couple OUT through a capacitor; its DC level is not specified, so the load sets
  its own bias.
- Keep VCON within 0.5 to 2.5 V and always driven; no maximum rating is given.
- Keep the part within -20 to +70 C.

## Open points

- Tuning slope sign and value, absolute maximum ratings and phase noise at
  38.4 MHz are not in the sheet.
- The land pattern needs assembly review.

Compact facts are in `evidence/source.json`; the PDF is in the ignored
`cache/sdr-clock/pdf/XO-0081_TY.pdf`.
