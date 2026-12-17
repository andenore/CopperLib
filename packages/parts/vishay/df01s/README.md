# df01s

Import `github.com/andenore/CopperLib/packages/parts/vishay/df01s`.
Exports: `DF01S`.

- `DF01S`: Vishay single-phase glass-passivated bridge rectifier in case DFS, an
  SMD DIP-4 with an 8.3 x 6.35 mm body and 3.3 mm maximum height. Ratings:
  - VRRM 100 V, VRMS 70 V.
  - IF(AV) 1.0 A at 40 C, IFSM 50 A.
  - VF 1.1 V per diode at 1 A.
  - IR 5 uA at 25 C.
  - TJ -55 to +150 C.
  - UL E54214.

  The orderable reel is DF01S-E3/77 (1500 pieces).
  Source: [DF005S..DF10S data sheet, 09-Jul-2020](https://www.vishay.com/docs/88573/dfs.pdf),
  page 1 (ratings) and page 4 (outline, mounting pad layout).

The leads are not numbered in the data sheet. CopperLib numbers them by their
position in the page 4 top view:

| Pin | Name    | Mark | Position     |
|-----|---------|------|--------------|
| 1   | `PLUS`  | +    | top right    |
| 2   | `AC_2`  | ~    | bottom right |
| 3   | `AC_3`  | ~    | bottom left  |
| 4   | `MINUS` | -    | top left     |

`+` and `-` are on the same lead row; both `~` leads are on the other row.

`footprints/Vishay_DFS.kicad_mod` follows the page 4 mounting pad layout:

- Pads are 1.5 mm across (1.20 mm minimum) by 1.52 mm along the leads.
- Pitch is 5.1 mm and the outer span is 10.26 mm, the stated maximum.

KiCad's `Diode_SMD:Diode_Bridge_Vishay_DFS` is not used: its 2 mm pads give a
10.74 mm span, which is above Vishay's maximum.

## Board obligations

- PoE PD (Silvertel Ag5405): fit two bridges, one on the data-pair centre taps
  (V1/V2) and one on the spare-pair centre taps (V3/V4). Connect both `PLUS`
  pins to VIN_P and both `MINUS` pins to VIN_N.
- Each AC pair sees the full PSE voltage, up to 57 V DC. VRRM is 100 V, so
  only a 43 V margin is left for surges. A 58 V TVS (`vishay/smaj58a`) across
  VIN_P/VIN_N is the usual protection.
- A class 4 PD can draw about 0.6 A per bridge, or up to 0.9 A through a single
  bridge when power comes on one pair set only. IF(AV) of 1 A is rated at 40 C
  ambient with a 13 x 13 mm pad per lead. Give the `+`/`-` leads copper area,
  and check the derating curve (Figure 1) against the enclosure temperature.
- Keep cable-side creepage between this bridge and the isolated side of the
  board (Ag5405 barrier).

## Open points

- Lifecycle and stock of DF01S-E3/77 were not checked on a distributor page.

Compact facts and the source hash are in `evidence/source.json`. The PDF is in
the ignored `cache/sdr-power/dl2/`.
