# sky13374-397lf

Import `github.com/andenore/CopperLib/packages/parts/skyworks/sky13374-397lf`.
Exports: `SKY13374_397LF`.

- `SKY13374_397LF`: Skyworks 300 kHz to 6.0 GHz SOI SPDT switch in a 12-pin
  2 x 2 mm QFN. Source: [data sheet 201447L, September 18, 2015](https://www.skyworksinc.com/-/media/SkyWorks/Documents/Products/601-700/SKY13374_397LF_201447L.pdf),
  Figure 2 and Tables 1-4 (pins, ratings, specifications, truth table),
  Figure 8 (PCB footprint), Figure 10 (package). Skyworks lists it as In
  Production (2026-12-03).
- Pins: `RF1` (2, common), `RF2` (11), `RF3` (5), `V1` (7), `V2` (8),
  `VBATT` (9), `NC` (1), grounds `GND_3`, `GND_4`, `GND_6`, `GND_10`, `GND_12`
  and the exposed pad `EP` (13).
- Truth table: V1 = 0, V2 = 0 shutdown (5 uA); V1 = 1, V2 = 0 RF1-RF2;
  V1 = 0, V2 = 1 RF1-RF3; both high is undefined. Logic 1 is 1.65 to 3.0 V.
  Logic 0 is 0 to 0.30 V in Table 3 but -0.1 to 0 V in the Table 4 note: drive
  it to ground. VBATT 2.5 to 4.8 V, 40 uA typical.
- RF (typical): insertion loss 0.35 dB below 1 GHz, 0.45 dB at 1-2.2 GHz,
  0.50 dB at 2.2-3 GHz, 0.8 dB at 4.9-6 GHz; isolation 34 / 28 / 22 dB;
  return loss 17 dB; IP0.1dB +39 dBm; IIP3 +68 dBm; 1.2 us switching.

`footprints/Skyworks_SKY13374-397LF_QFN-12_2x2mm.kicad_mod` is authored from
Figure 8: twelve 0.200 x 0.440 mm lands whose inner edge is 0.710 mm from the
centre, 0.5 mm pitch, and a 0.76 x 0.76 mm exposed solder area. The R0.20
pin-1 notch in that area is not reproduced. KiCad has no footprint for this
part.

## Board obligations

- Ground the exposed pad through a low-impedance path (Table 1 note): vias in
  the pad to the ground plane, and ground every GND pin.
- No external DC blocks are needed on RF1/RF2/RF3 (internal negative voltage
  generator), but the data sheet gives no DC limit for those pins: keep any
  DC (for example a transceiver TX bias) off the switch ports.
- Optional decoupling on VBATT and the control lines (functional description).
- Run 50 ohm lines (or the board's chosen CPWG) to RF1/RF2/RF3 with ground
  vias along them; the data sheet gives no layout beyond the footprint.

## Open points

- The evaluation board layout (Figure 7) is an assembly drawing only; no
  copper reference was available. RF layout is unqualified.
- Startup from shutdown takes 20 us; the board's control timing must allow it.

Compact facts and the source hash are in `evidence/source.json`; the PDF is in
the ignored `cache/sdr-rf/`.
