# si53304

Import `github.com/andenore/CopperLib/packages/parts/skyworks/si53304`.
Exports: `SI53304_B_GM`.

- `SI53304_B_GM`: Skyworks (formerly Silicon Labs) Si53304 6-output universal
  (any-format) buffer with a glitchless 2:1 input mux and one output enable per
  output, 32-QFN 5 x 5 mm, -40 to +85 C. The data sheet OPN is `Si53304-B-GM`;
  append `R` (`Si53304-B-GMR`) for tape and reel (Table 1.2 note 1).
  Source: [Si5330x data sheet Rev. 1.0, November 5, 2021](https://www.skyworksinc.com/-/media/Skyworks/SL/documents/public/data-sheets/si5330x-datasheet.pdf),
  Tables 1.1-1.2 (p2), sections 2.1-2.12 (p5-14), Tables 3.1-3.3 (p20-21),
  Table 3.14 (p28), Table 5.4 (p45-47), Table 6.2 (p60), Table 7.2 (p63).

Pins (Table 5.4): `OE0` 1, `SFOUTA1` 2, `SFOUTA0` 3, `Q0b` 4, `Q0` 5, `GND` 6,
`VDD` 7, `CLK_SEL` 8, `OE1` 9, `CLK0` 10, `CLK0b` 11, `OE2` 12, `OE3` 13,
`CLK1` 14, `CLK1b` 15, `OE4` 16, `VREF` 17, `VDDOA` 18, `VDDOB` 19, `Q5b` 20,
`Q5` 21, `SFOUTB0` 22, `SFOUTB1` 23, `OE5` 24, `Q4b` 25, `Q4` 26, `Q3b` 27,
`Q3` 28, `Q2b` 29, `Q2` 30, `Q1b` 31, `Q1` 32, `GND_PAD` 33. The data sheet's
`SFOUTA[1]` etc. are written `SFOUTA1`. Bank A is Q0-Q2 on VDDOA, Bank B is
Q3-Q5 on VDDOB.

`footprints/Skyworks_32-QFN_5x5mm_P0.5mm_EP2.25mm.kicad_mod` uses the Table 7.2
land-pattern midpoints: pad centres 4.57 mm apart, pads 0.25 x 0.64 mm, a
2.25 mm centre pad, and the specified stencil of four 0.75 mm openings on
1.15 mm pitch. The pinned KiCad library's 5 x 5 mm 32-pin QFNs have 2.1 mm or
>= 3.1 mm centre pads, outside Table 7.2's 2.20-2.30 mm.

## Board obligations

- Supplies: VDD 1.71 V to 3.63 V and VDDOA/VDDOB 1.71 V to 3.63 V, absolute
  maximum 3.8 V; the allowed set depends on format (Table 3.1). An LVCMOS clock
  input is not supported at VDD = 1.8 V, so a single-ended oscillator needs
  VDD = 2.5 V or 3.3 V. Bypass VDD, VDDOA and VDDOB each with 1.0 uF placed as
  close to the pin as possible. Solder the GND pad; thermal data assume vias.
- Output format per bank from the three-level `SFOUTx1`/`SFOUTx0` straps (Table
  2.4; low = 0, high = 1, open = internal VDD/2 bias):

  | SFOUTx1 / SFOUTx0 | 3.3 V | 2.5 V | 1.8 V |
  | --- | --- | --- | --- |
  | open / open | LVPECL | LVPECL | not available |
  | 0 / 0 | LVDS | LVDS | LVDS |
  | 0 / 1 | LVCMOS 24 mA | LVCMOS 18 mA | LVCMOS 12 mA |
  | 1 / 0 | LVCMOS 18 mA | LVCMOS 12 mA | LVCMOS 9 mA |
  | 1 / 1 | LVCMOS 12 mA | LVCMOS 9 mA | LVCMOS 6 mA |
  | open / 0 | LVCMOS 6 mA | LVCMOS 4 mA | LVCMOS 2 mA |
  | open / 1 | low-power LVPECL | low-power LVPECL | not available |
  | 0 / open | CML | CML | CML |
  | 1 / open | HCSL | HCSL | not available |

  So a 1.8 V bank supports only LVDS, CML and LVCMOS. Strap levels are in the
  VDD domain: high >= 0.8 VDD, low <= 0.2 VDD, open/mid 0.45-0.55 VDD. Do not
  pull a three-level pin with a weak resistor where "open" is intended.
- LVCMOS outputs: Q and Qb are in phase (AC characteristics table, p26 note 7);
  33 ohm series resistors for the 0/1, 1/0 and 1/1 settings, 0 ohm for open/0
  (Table 2.7). 1.5 V or 1.2 V receivers can use the Figure 2.11 divider from a
  1.8 V bank. Unused outputs should be left unconnected (section 2.11).
- `OEx`: high or open enables the output (internal pull-up); low holds an
  LVCMOS output's Q and Qb low. The enable is synchronous to the input clock.
- `CLK_SEL`: high selects CLK1, low (or open, internal pull-down) selects CLK0;
  switching is glitchless; do not toggle faster than 1/250 of the slower input
  clock. The synchronous features need an input of at least 1 MHz.
- Single-ended (LVCMOS) input on CLKx: drive from a 2.5/3.3 V source with a
  series resistor matching the trace impedance, and hold CLKxb at VDD/2 -
  either the 1 kohm / 1 kohm divider of Figure 2.2 (dc) or Figure 2.3 (ac,
  with a second divider biasing CLKx), or tie CLKxb to `VREF` with 100 nF to
  ground (Figure 2.6). Leave `VREF` floating with differential inputs. Use at
  least 1.0 V/ns slew. Differential inputs: 0.2-2.2 V p-p, ac-coupled with
  100 ohm across the pair (Figure 2.1). An unused input may be left open
  (internal bias gives a defined low).
- The data sheet does not specify a clipped-sine input; such a source would
  have to meet the LVCMOS or differential input limits above.

## Open points

- The land pattern needs assembly review. Per-load termination (AD9364 XTALN
  amplitude, FX3 CLKIN at 1.8 V, FPGA bank standard) is board work.

Compact facts and the source hash are in `evidence/source.json`; the PDF is in
the ignored `cache/sdr-clock/`.
