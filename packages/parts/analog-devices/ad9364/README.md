# ad9364

Import `github.com/andenore/CopperLib/packages/parts/analog-devices/ad9364`.
Exports: `AD9364BBCZ`.

- `AD9364BBCZ`: Analog Devices AD9364 RF agile transceiver, 1T1R, 70 MHz to 6 GHz, 12-bit ADC/DAC,
  -40..+85 °C, 144-ball CSP_BGA 10 x 10 mm at 0.8 mm pitch (BC-144-7). All 144 balls are declared.
  Footprint `footprints/ADI_BC-144-7_CSP_BGA-144_10x10mm_P0.8mm.kicad_mod`.

No production qualification is claimed. Pin map, supply limits and the obligations below are source facts;
RF matching, land pattern, assembly, signal integrity and the RF prototype remain open. RF circuitry around
this part must follow the [hard-macro review checklist](../../../../docs/hard-macro-review-checklist.md).

## Sources

Download to the ignored repository-root `cache/ad9364/src/`; hashes are also in `evidence/contract.json`.

| File | Document | SHA-256 |
| --- | --- | --- |
| `AD9364.pdf` | [AD9364 data sheet, Rev. C (7/14), D11846-0-7/14(C)](https://www.analog.com/media/en/technical-documentation/data-sheets/AD9364.pdf) | `f4bfe46c00beb62c141c98f395e933d1f49412ad203d0a94e66bc9186dda571b` |
| `AD9361_Reference_Manual_UG-570.pdf` | [AD9361 Reference Manual UG-570, Rev. A](https://www.analog.com/media/en/technical-documentation/user-guides/AD9361_Reference_Manual_UG-570.pdf) | `51770371c48a7320f7ce540ed554b1f276e85e6e099a76c1e74e3929101e92dc` |

Locators: ball map Figure 2 (p11, top view); pin functions Table 13 (pp11-14); supply, logic, clock and auxiliary
converter limits Table 1 (pp3-7); currents Tables 2-10 (pp7-9); absolute maximum Table 11 (p10); powering
pp29-30 and Figures 74-75; outline Figure 76 (p31, BC-144-7, drawing 11-18-2011-A, JEDEC MO-275-EEAB-1).

**UG-673, the AD9364 reference manual, was not obtained.** It is not a public PDF on analog.com (every tried
path under `/media/en/technical-documentation/user-guides/` returns 404; the product page points to the
design-file request form). UG-570 is the manual of the AD9361, the 2T2R sibling in the same 10 x 10 mm
144-ball package; everything cited from it below is AD9361 text applied by analogy and is marked "UG-570".
No third-party mirror was used. A separate BC-144-7 outline PDF was not found either; Figure 76 is that
drawing.

`evidence/ball-table.json` holds the 144 balls with the Table 13 mnemonic and type, the Figure 2 cell text and
the Figure 2 legend colour. Table 13 and Figure 2 agree on every ball (independent PyMuPDF extraction of both).

## Pins

Names are the Table 13 mnemonic with `/` written `_`; the ball is appended where a mnemonic repeats
(`VSSA_A1`, `VSSD_D12`, `VDDA1P3_RX_TX_A7`, `NC_A3`). Rows A..H, J..M (no I).

| Group | Pins |
| --- | --- |
| Rx inputs | `RXA_P` M1, `RXA_N` M2, `RXB_P` H1, `RXB_N` J1, `RXC_P` K1, `RXC_N` L1 |
| Tx outputs | `TXA_P` M7, `TXA_N` M8, `TXB_P` M9, `TXB_N` M10 |
| Tx monitor, external LO | `TX_MON` M5, `TX_EXT_LO_IN` A12, `RX_EXT_LO_IN` G1 |
| Reference | `XTALP` M11, `XTALN` M12, `RBIAS` L4 |
| Auxiliary converters | `AUXADC` L5, `AUXDAC1` B3, `AUXDAC2` C3 |
| GPO (VDD_GPO) | `GPO_0` B7, `GPO_1` B6, `GPO_2` B5, `GPO_3` B4 |
| Data port 0 (Tx in LVDS) | `P0_D0_TX_D0_N` .. `P0_D11_TX_D5_P` (D7-D11, E7-E12, F8) |
| Data port 1 (Rx in LVDS) | `P1_D0_RX_D0_N` .. `P1_D11_RX_D5_P` (H8, J7-J12, K7-K11) |
| Data clocks and framing | `DATA_CLK_P` G11, `DATA_CLK_N` H11, `FB_CLK_P` F10, `FB_CLK_N` G10, `RX_FRAME_P` G8, `RX_FRAME_N` G7, `TX_FRAME_P` G9, `TX_FRAME_N` H9 |
| Control (VDD_INTERFACE, CMOS) | `ENABLE` G6, `TXNRX` H4, `EN_AGC` G5, `SYNC_IN` H5, `RESETB` K5, `CTRL_IN0`..`CTRL_IN3`, `CTRL_OUT0`..`CTRL_OUT7`, `CLK_OUT` J6, `TEST_ENABLE` C4 |
| SPI (VDD_INTERFACE, CMOS) | `SPI_ENB` K6, `SPI_CLK` J5, `SPI_DI` J4, `SPI_DO` L6 |
| VCO LDOs | `TX_VCO_LDO_OUT` B11 -> `VDDA1P1_TX_VCO` A11; `RX_VCO_LDO_OUT` G2 -> `VDDA1P1_RX_VCO` G3 |
| No connect | `NC_A3`, `NC_M3` |

`connection = optional` only on `XTALP` (open with an external clock), `RX_FRAME_N` and `DATA_CLK_N` (open in
CMOS mode). `NC_A3`/`NC_M3` are `do_not_connect`. Every supply and ground ball, both VCO LDO pins, `RBIAS`,
`TEST_ENABLE` and `RESETB` are `required`. All other balls keep the normal policy: the data sheet gives a
termination for most unused balls (below), and where it is silent the board must declare its own `no_connect`.

Logic thresholds (VIH/VIL 0.8/0.2 x VDD_INTERFACE, VOH/VOL 0.8/0.2 x VDD_INTERFACE) are declared on the
CMOS-only control and SPI balls. Data-port balls carry the VDD_INTERFACE supply and absolute limits only,
because they are CMOS or LVDS by register setting. GPO outputs are 0.8/0.2 x VDD_GPO.

## Supplies

| Rail | Balls | Operating | Abs. max | Typical current |
| --- | --- | --- | --- | --- |
| 1.3 V analog/digital (VDDA1P3_*, VDDD1P3_DIG) | A7-A10, D3 (RX_TX); D2 (RX_RF); E2 (RX_LO); E3 (TX_LO_BUFFER); F2 (RX_VCO_LDO); B9 (TX_LO); B10 (TX_VCO_LDO); J3 (RX_SYNTH); K3 (TX_SYNTH); K4 (BB); F12 (DIG) - 15 balls | 1.267..1.33 V (1.3 V typ) | 1.4 V | all 1.3 V inputs together: Rx TDD 175..275 mA, Tx TDD 160..490 mA, FDD 345..620 mA (by band, bandwidth, Tx power; Tables 5-10); sleep 180 µA |
| Tx output bias (balun centre tap or chokes from 1.3 V) | TXA_P/N, TXB_P/N | 1.3 V nominal | - | about 75 mA per side at full power (UG-570 p69; 150 mA per transmitter, p125). Not stated whether this is inside the Table 5-10 totals |
| VCO supplies | A11 (VDDA1P1_TX_VCO), G3 (VDDA1P1_RX_VCO), fed only from B11/G2 | not stated (`?`) | 1.4 V (VDDx) | not stated |
| VDD_INTERFACE | H12 | CMOS 1.14..2.625 V (1.2..2.5 V nominal); LVDS 1.71..2.625 V (1.8 or 2.5 V) | 3.0 V | CMOS DDR: 2.7..5.2 mA at 1.2 V, 4.1..8.0 mA at 1.8 V, 6.0..11.5 mA at 2.5 V; sleep 45/84/150 µA. LVDS not given |
| VDD_GPO | B8 | 1.3..3.3 V nominal +-5 % (declared 1.235..3.465 V); 1.3 V when GPO/AUXDAC unused | 3.9 V | 50 µA no load, plus up to 10 mA per GPO and per AUXDAC |
| Ground | 35 x VSSA, 8 x VSSD | 0 V | - | - |

VDD_INTERFACE: Table 1 gives the CMOS and LVDS limits as "nominal settings" with a separate +-5 % tolerance;
1.14, 1.71 and 2.625 V are exactly 1.2 V, 1.8 V and 2.5 V with 5 % applied, so they are read as
tolerance-inclusive. VDD_GPO: Table 13 B8 says "2.5 V to 3.3 V", Table 1 and UG-570 say 1.3 V to 3.3 V; the
Table 1 range is declared. The LVDS minimum cannot be expressed in one pin range: the board checks it.

## Footprint

Figure 76: 10.00 mm body (9.90..10.10), 12 x 12 balls at 0.80 mm, 8.80 mm ball matrix (0.60 mm edge to first
ball centre, reference), ball 0.40/0.45/0.50 mm, 1.70 mm maximum height, A1 at the top left in top view. No
exposed pad.

The land is authored here: 0.3556 mm (14 mil) round copper, paste on the land, mask opening left to the board
rule, A1 at (-4.4, -4.4) mm, columns along +x and rows along +y, fab outline 10 x 10 mm, courtyard 12 x 12 mm
(body + 1.0 mm, as KiCad BGAs; not an ADI figure). The 14 mil land is UG-570 p119 ("recommended BGA land size
is 14 mils", Figure 87, AD9361 evaluation board). KiCad's `Package_BGA` `LFBGA-144_10x10mm_Layout12x12_P0.8mm`
and `UFBGA-144_10x10mm_Layout12x12_P0.8mm` have the same grid, pitch, body and row letters but 0.40 mm lands
taken from ST data sheets, so they are not used. Pads equal part pins (144 each). SHA-256
`1d64fd0280b5f590cba65225eda9e670baa2a527d162011eae533ba8ab58ea4b`. `height = 1.7mm` (Figure 76 maximum). No 3D
model is bound. θJA 32.3 °C/W still air, JEDEC 2S2P (Table 12).

## Carrier obligations

DS = AD9364 data sheet Rev. C; UG-570 = AD9361 manual (by analogy, see Sources). None of this is
machine-enforced beyond the pin policies above.

### Reference, reset and straps

- `RBIAS` (L4): 14.3 kΩ, 1 % to ground (DS Table 13; UG-570 p120).
- `RESETB` (K5): asynchronous, low resets. UG-570 p120: 10 kΩ pull-up to VDD_INTERFACE; pull low to reset.
  The data sheet gives no reset pulse width.
- `TEST_ENABLE` (C4): ground for normal operation; the part does not function otherwise (DS Table 13; UG-570).
- `SYNC_IN` (H5): ground when unused (DS).

### Supply filtering and ordering

- Three supplies: 1.3 V (VDDD1P3_DIG and every VDDAx), VDD_INTERFACE, VDD_GPO (DS p30).
- Low-noise option (DS Figure 74): the 1.3 V analog rail split over two ADP1755 LDOs ("1.3V_A", "1.3V_B"),
  1.8 V from an ADP2164, 3.3 V for VDD_GPO. Space-optimised option (DS Figure 75): ADP5040 with a 1.2 A buck
  and a 1.3 V LDO, 300 mA LDOs for 1.8 V and 3.3 V. A switcher directly on 1.3 V is allowed when optimal noise
  is not required (DS p30).
- UG-570 pp124-125: route each 1.3 V ball to a common supply point by its own trace ("finger"): separate traces
  for TX_LO (B9), TX_LO_BUFFER (E3), RX_VCO_LDO (F2), DIG (F12), RX_SYNTH (J3), TX_SYNTH (K3), BB (K4);
  B10 shorted to B9, D2 to D3, D3 to E3, E2 to F2 (DS: B10 "connect to B9", D2 "connect to D3", F2 "connect to
  E2"). For best FDD phase noise feed RX_SYNTH, TX_SYNTH, RX_LO, RX_VCO_LDO, TX_LO and TX_VCO_LDO from a
  separate low-noise LDO; this also reduces Rx VCO frequency kicks from Tx-power transients (pp125-126).
- VCO LDOs: `TX_VCO_LDO_OUT` (B11) to `VDDA1P1_TX_VCO` (A11) only, `RX_VCO_LDO_OUT` (G2) to `VDDA1P1_RX_VCO` (G3)
  only, each with 1 µF in series with 1 Ω to ground (a 1 Ω-ESR capacitor may replace the pair) (DS Table 13;
  UG-570 p120, Table 55).
- At least 0.1 µF at each supply ball; 10 µF on J3 and K3; 10 µF and 0.1 µF at each Tx balun DC feed, which
  is fed by a via directly from the 1.3 V plane (UG-570 pp120, 124-125).
- Noise: the 1.3 V domain is the sensitive one, low frequencies most (UG-570 Table 54: 16 mV ripple at 40 kHz
  degrades 10 MHz LTE Rx EVM from -37.8 to -24.9 dB). A switcher on 1.3 V should switch above 1 MHz (UG-570
  p122). VDD_INTERFACE and VDD_GPO are less critical.
- Ordering: VDD_GPO must rise as fast as or faster than the 1.3 V domain (UG-570 p120). No other sequence
  between 1.3 V and VDD_INTERFACE is stated in either source.

### Data port: LVDS versus CMOS

- CMOS: VDD_INTERFACE 1.2..2.5 V nominal (1.14..2.625 V). One or both ports; P0/P1 are 12-bit bidirectional.
  Use `FB_CLK_P` as input and tie `FB_CLK_N` to ground; use `TX_FRAME_P` and tie `TX_FRAME_N` to ground; use
  `RX_FRAME_P` and `DATA_CLK_P` and leave `RX_FRAME_N` and `DATA_CLK_N` open (DS Table 13). Levels 0.8/0.2 x
  VDD_INTERFACE; DATA_CLK at most 61.44 MHz (tCP 16.276 ns at 1.8 V and 2.5 V, DS Table 1).
- LVDS: VDD_INTERFACE 1.8 V or 2.5 V (1.71..2.625 V; DS Table 1, Table 13 H12; UG-570 p120). P0 is the Tx
  input bus (`TX_D[5:0]`, with `FB_CLK`, `TX_FRAME`) and P1 the Rx output bus (`RX_D[5:0]`, with `DATA_CLK`,
  `RX_FRAME`); both ports are always enabled and cannot be swapped (UG-570 p111). The AD9364 Tx-side inputs
  have internal 100 Ω differential termination (DS Table 1 "Receiver Differential Input Impedance").
  Table 13 also says "with internal LVDS termination" for the P1 Rx outputs; whether the baseband receiver
  must still terminate them is not stated (inference: terminate at the receiver, as usual for LVDS).
  Inputs 825..1575 mV per line, ±100 mV threshold; outputs 1025..1375 mV, at least 150 mV differential
  (programmable in 75 mV steps), 1200 mV offset. DATA_CLK up to 245.76 MHz (tCP 4.069 ns).
  Traces at most 12 inches, pairs close and length-matched (UG-570 p106).
- In both modes SPI, ENABLE, TXNRX, EN_AGC, SYNC_IN, RESETB, CTRL_IN/OUT and CLK_OUT stay CMOS at
  VDD_INTERFACE: the baseband bank driving them must use the same voltage.
- ENABLE/TXNRX pulses at least one FB_CLK cycle (DS p29). SPI: SPI_CLK period at least 20 ns, 4-wire or 3-wire
  (SPI_DO high-Z in 3-wire mode, read data on SPI_DI).

### Reference clock (XTALP/XTALN)

- Crystal between XTALP and XTALN: 19..50 MHz (DS Table 1).
- External clock: 10..80 MHz, AC-coupled into `XTALN`, `XTALP` open (DS Table 1, Table 13). Level 1.3 V p-p
  typical in DS Table 1; UG-570 pp15 and 120 make 1.3 V p-p the maximum ("lower swings can be used but will
  limit performance"), clipped sine or CMOS, highest possible slew rate. XTALN is about 10 kΩ || 10 pF.
  Phase-noise target: UG-570 Figure 2.

### RF ports

The carrier uses RXA, RXB, TXA and TXB (an AD9361 schematic would call these RX1A, RX1B, TX1A, TX1B; the
AD9364 has one channel and these are its port names).

- `RXC_P` (K1), `RXC_N` (L1): unused, tie to ground (DS Table 13 "Unused pins must be tied to ground").
- RXB and RXC degrade above 3 GHz; use RXA above 3 GHz (DS Table 13; UG-570 p62).
- Rx inputs carry about 0.6 V DC bias: AC-couple as the external circuit requires; maximum safe input
  +2.5 dBm peak (DS Table 11; UG-570 p62). Differential use gives the best NF and IP2.
- Tx outputs: bias each used pair to 1.3 V through low-DCR chokes or a balun centre tap, AC-couple the RF
  path; preferred differential load 50 Ω at the balls (UG-570 p69). An unused Tx pair is tied to 1.3 V (DS
  Table 13); on this carrier both pairs are used.
- `TX_MON` (M5): Tx power monitor input, TDD only, needs a matching network; maximum input level 4 dBm
  (DS Table 1), absolute 9 dBm peak (Table 11). Tie to ground if unused (DS Table 13).
- `TX_EXT_LO_IN` (A12), `RX_EXT_LO_IN` (G1): ground when unused; if used, series coupling capacitor (internally
  DC-biased) (DS Table 13; UG-570 p120).
- Matching, baluns and their placement set RF performance; RF traces on a solid, unbroken ground reference,
  no vias in RF traces, short balun-to-ball lines (UG-570 pp118, 120).

### AUXADC, AUXDAC, GPO

- `AUXADC` (L5): 12-bit, input 0.05 V..VDDA1P3_BB - 0.05 V; tie to ground if unused (DS Table 1, Table 13).
- `AUXDAC1` (B3), `AUXDAC2` (C3): 10-bit, 0.5 V..VDD_GPO - 0.3 V, 10 mA. No unused-pin rule is stated.
- `GPO_0`..`GPO_3`: 3.3 V capable push-pull outputs on VDD_GPO, 10 mA, VOH 0.8 x / VOL 0.2 x VDD_GPO;
  SPI-controlled or slaved to the ENSM (e.g. T/R switch, LNA enable). No unused-pin rule is stated.
- `VDD_GPO` (B8): 1.3..3.3 V nominal (see Supplies); when GPO and AUXDAC are unused it must still be supplied,
  at 1.3 V (DS Table 1, Table 13). Set it to the logic level of whatever the GPOs drive.

### Grounding

- VSSA and VSSD tie directly together on the board: one ground plane (DS Table 13).
- Solid ground reference planes under the RF layers, no splits under RF traces, ground flood to the board
  edge at RF launches (UG-570 pp117-118). Digital data lines on inner layers away from RF (UG-570 p117).
- Fan-out on the evaluation board: 10 mil escape, 6 mil via with 12 mil keepout, 22 mil land-to-via, one trace
  between lands (UG-570 p119).

## Unresolved

- UG-673 not obtained; AD9364-specific layout, supply and unused-pin guidance comes from the data sheet and
  from UG-570 (AD9361).
- Land 0.3556 mm is the UG-570 (AD9361) value; mask definition (SMD/NSMD) and paste aperture are not given.
- VDDA1P1_*_VCO voltage and VCO LDO current are not stated.
- Per-ball supply currents, VDD_INTERFACE current in LVDS mode, and whether the Tx bias current is inside the
  Table 5-10 totals are not stated.
- VDD_GPO range: Table 13 (2.5..3.3 V) disagrees with Table 1 (1.3..3.3 V); tolerance reading of both
  VDD_INTERFACE and VDD_GPO is an interpretation (see Supplies).
- Absolute maximum of GPO, AUXDAC, AUXADC, RBIAS and XTALP/XTALN is not listed.
- Open-pin policy for unused AUXDAC, GPO, CTRL_OUT, CTRL_IN, CLK_OUT, SPI_DO, EN_AGC and unused data-port balls
  is not stated.
- Internal pulls and output reset states are not documented. Power-up sequence beyond VDD_GPO >= 1.3 V slew
  is not stated. RESETB pulse width is not stated.
- `XTALP`/`XTALN` are typed I in Table 13 and declared `passive` for the crystal case.
- No 3D model bound.
