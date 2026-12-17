# 5cea4f23

Import `github.com/andenore/CopperLib/packages/parts/intel/5cea4f23`.
Exports: `CYCLONE_5CEA4F23`.

- `CYCLONE_5CEA4F23`: Altera (Intel) Cyclone V E FPGA, member A4, in the F23 package: 484-ball FineLine BGA,
  wire bond, 23 x 23 mm, 22 x 22 balls at 1.0 mm. All 484 balls are declared.
  Footprint `footprints/Altera_FBGA-484_23x23mm_P1.0mm_NSMD0.38.kicad_mod`.

"5CEA4F23C8N" is the device (5CEA4), package (F23), grade (C8: commercial, TJ 0..85 °C, speed grade 8) and lead-free
suffix (N) without the hard-IP letter. Orderable codes are `5CEBA4F23C8N` (B: no hard PCIe, no hard memory
controller) and `5CEFA4F23C8N` (F: no hard PCIe, up to 2 hard memory controllers) (device overview 683694,
Figure 1). The F484 table of PT-5CEFA4 has the same bank and function on every ball as PT-5CEBA4; the part
is generated from PT-5CEBA4. No production qualification is claimed. Pin map, supply limits and the
obligations below are source facts; land pattern, assembly, power integrity and signal integrity remain open.

## Generation

`generate.py` renders `part.copper` and the footprint from `evidence/pinout.json`; `--check` fails on stale
outputs. `--derive cache/5cea4/src` rebuilds `evidence/pinout.json` from the cached vendor `.txt` pin-out
files (parsed as tab-separated text only). Rerunning `--derive` reproduces the committed evidence byte for byte.

Pin naming:

| Pins | Name |
| --- | --- |
| User I/O | `IO_<bank>_<ball>`, `connection = optional`; trailing comment: true LVDS channel (`DIFFIO_TX/RX_<ch><p/n>`), emulated output channel (`DIFFOUT_…`), clock input, PLL, RZQ, configuration and DQS functions |
| Dedicated configuration / JTAG | `MSEL0`..`MSEL4`, `nCE`, `nCONFIG`, `nSTATUS`, `CONF_DONE`, `DCLK`, `AS_DATA0`..`AS_DATA3`, `nCSO`, `TCK`, `TMS`, `TDI`, `TDO` |
| Supplies | `VCC_<ball>`, `VCCIO<bank>_<ball>`, `VCCPD1A2A_<ball>`, `VCCPD3A_W6`, `VCCPD3B4A_<ball>`, `VCCPD5A_P21`, `VCCPD5B_<ball>`, `VCCPD7A8A_<ball>`, `VCCPGM_<ball>`, `VCCA_FPLL_<ball>`, `VCC_AUX_<ball>`, `VCCBAT` |
| References | `VREFB<bank>N0`, `RREF` (pin-out name `RREF_TL`) |
| Ground / unused | `GND_<ball>` (102), `DNU_<ball>` (4, do not connect), `NC_<ball>` (34, do not connect) |

Supply pins declare the CV-51002 Table 4 recommended-operating range. VCCIO/VCCPD/VCCPGM declare the span from
the lowest to the highest selectable nominal; the board must hold the selected nominal's ±5 % (below).

## Sources

Downloaded from docs.altera.com (the former intel.com literature URLs return 404) into the ignored
`cache/5cea4/src/`. Byte counts, SHA-256 and URLs of every file are in `evidence/sources.json`.

| File | Document | Used for |
| --- | --- | --- |
| `5ceba4.txt` | Pin Information for the Cyclone V 5CEBA4 Device, PT-5CEBA4 v1.1 | F484 ball table (`fbb503b1…`) |
| `5cefa4.txt`, `5ceba2.txt`, `5ceba5.txt`, `5ceba7.txt`, `5ceba9.txt` | PT-5CEFA4 1.3, PT-5CEBA2 1.1, PT-5CEBA5 1.0, PT-5CEBA7 1.3, PT-5CEBA9 1.2 | variant and migration comparison |
| `cv_51002.pdf` | Cyclone V Device Datasheet CV-51002 2023.05.23 | Table 2 abs. max, Table 4 recommended operating conditions, Table 55 POR delay, Tables 57-58 FPP timing |
| `pcg-01014.pdf` | Cyclone V Device Family Pin Connection Guidelines PCG-01014-3.2 | connection rules pp. 2-19, notes p. 22, Cyclone V E power example pp. 44-45 |
| `cv_5v2.pdf` | Cyclone V Device Handbook Vol. 1, CV-5V2 2023.10.18 | I/O (CV-52005 Tables 5-9, 5-10, 5-14, 5-15, 5-35, VCCPD sharing 5-19), configuration (CV-52007 Table 7-2, 7-3, Figure 7-6), JTAG (Table 9-4), power (CV-52010 Figure 10-3, Table 10-1) |
| `cv_51001.pdf` | Cyclone V Device Overview 683694 2026.03.16 | ordering code, package plan |
| `an114.pdf` | AN 114 Board Design Guidelines, 683481 2026.09.08 | Table 3 land size |
| `04r00434-01.pdf` (also `04r00473-00`, `04r00505-00`) | 484-Pin FBGA Wire Bond A:2.00 outline, 04R-00434-2.0 | body, pitch, ball, height |

## Banks

The pin-out file prints no totals. Counts below are counted from its F484 table and agree with handbook
Table 5-14 (A4 F484: 224 user I/O) and Table 5-35 (A2/A4 484-pin FBGA true LVDS: top 20/20, left 4/4,
right 8/8, bottom 24/24 TX/RX). Each I/O ball is one half of a true LVDS TX or RX channel.

| Bank | I/O | LVDS TX / RX channels | VCCIO balls | VCCPD | Dedicated clock and other functions |
| --- | --- | --- | --- | --- | --- |
| 2A (left) | 16 | 4 TX (L9, L12, L13, L16) / 4 RX (L10, L11, L14, L15) | D4 J1 R1 Y4 | VCCPD1A2A E1 J2 R2 | none; VREFB2AN0 W1 |
| 3A (bottom) | 16 | 4 / 4 (B1..B8) | T6 Y8 | VCCPD3A W6 | FPP DATA5..15, CLKUSR T8, PR_ERROR M7, PR_DONE M6, PR_READY R7; dedicated DCLK, AS_DATA0..3, nCSO, JTAG also in 3A; VREFB3AN0 Y7 |
| 3B (bottom) | 32 | 8 / 8 (B9..B24) | R8 T11 W10 Y13 | VCCPD3B4A W11 W12 W14 W17 | CLK0p/n M9/M8, CLK1p/n N9/P9, FPLL_BL_CLKOUT0/p/FB AB11, CLKOUT1/n AB10, FPLL_BL_FBp/n on M9/M8; VREFB3BN0 Y12 |
| 4A (bottom) | 48 | 12 / 12 (B25..B48) | U14 U19 W15 W20 AA16 AA21 | VCCPD3B4A (shared with 3B) | CLK2p/n V15/V14, CLK3p/n W16/V16, RZQ_0 AB13; VREFB4AN0 AB16 |
| 5A (right) | 16 | 4 / 4 (R1..R8) | P20 R18 | VCCPD5A P21 | nCEO T22, INIT_DONE T18, CRC_ERROR T17, DEV_CLRn P22, DEV_OE R21, CvP_CONFDONE R22, PR_REQUEST T20, RZQ_1 T19; VREFB5AN0 R20 |
| 5B (right) | 16 | 4 / 4 (R9..R16) | K18 M19 | VCCPD5B M17 N18 | CLK6p/n N16/M16, FPLL_BR_CLKOUT0/p/FB M22, CLKOUT1/n L22; VREFB5BN0 L20 |
| 7A (top) | 48 | 12 / 12 (T1..T24) | A16 B19 C12 C22 D15 E18 F11 F21 G14 H17 | VCCPD7A8A C10 D8 D14 D16 E11 | CLK10p/n H13/G13, CLK11p/n H16/H15, RZQ_2 B11; VREFB7AN0 C14 |
| 8A (top) | 32 | 8 / 8 (T25..T40) | A6 C7 E8 G7 | VCCPD7A8A (shared with 7A) | CLK8p/n E10/F9 (also FPLL_TL_FBp/n), CLK9p/n G10/F10, FPLL_TL_CLKOUT0/p/FB H8, CLKOUT1/n G8; VREFB8AN0 B8 |
| 9A (config) | 0 | - | VCCPGM F8 R19 V8 | - | MSEL0..4, nCE, nCONFIG, nSTATUS, CONF_DONE |

LVDS (CV-52005): all banks have true LVDS input buffers (RD OCT) and true LVDS output buffers; true LVDS
outputs cannot be tri-stated. Per Table 5-9, LVDS output needs VCCIO = 2.5 V; LVDS/RSDS/mini-LVDS/LVPECL
inputs are powered by VCCPD and need VCCPD = 2.5 V, which (VCCPD rule below) means the bank's VCCIO is 2.5 V
or lower. Every I/O, including true-LVDS RX pins, can be an emulated LVDS output (`DIFFOUT_…`) with an
external resistor network; emulated outputs can be tri-stated. LVDS SERDES uses the corner fPLLs in integer
mode; an fPLL cannot drive LVDS channels across to another I/O region. Reference clock for LVDS on A2/A4
(Table 5-11): banks on the bottom-right PLL use bank 4A clocks, bottom-left 3B, top-right 7A, top-left 8A.
Banks 2A, 3A and 5A have no dedicated clock input; CLK4, CLK5 and CLK7 do not appear in the F484 table. With a
single-ended standard only the `CLK<n>p` balls are dedicated PLL inputs (PCG p. 2).

## Supplies (CV-51002 Table 4; PCG-01014 pp. 16-19, 44)

| Rail | Balls | Required | Abs. max |
| --- | --- | --- | --- |
| VCC (core, periphery) | 26: J4 J10 J12 J14 J16 K3 K5 K11 K13 K15 L4 L10 L12 L14 L16 M11 M13 M15 N4 N10 N12 N14 P3 P11 P13 P15 | 1.1 V, 1.07..1.13 V (±30 mV). SC-suffix devices: 1.12..1.18 V (not this part) | 1.43 V |
| VCCIO2A/3A/3B/4A/5A/5B/7A/8A | 4/2/4/6/2/2/10/4 (table above) | per bank 1.2, 1.25, 1.35, 1.5, 1.8, 2.5, 3.0 or 3.3 V, ±5 % (3.3: 3.135..3.465; 2.5: 2.375..2.625; 1.8: 1.71..1.89; 1.2: 1.14..1.26) | 3.90 V |
| VCCPD1A2A/3A/3B4A/5A/5B/7A8A | 3/1/4/1/2/5 | 2.5, 3.0 or 3.3 V, ±5 % | 3.90 V |
| VCCPGM | F8 R19 V8 | 1.8, 2.5, 3.0 or 3.3 V, ±5 % | 3.90 V |
| VCCA_FPLL | F4 H19 M3 T3 T5 U18 | 2.5 V, 2.375..2.625 V | 3.25 V |
| VCC_AUX | D11 D18 E6 W7 W13 W18 | 2.5 V, 2.375..2.625 V | 3.25 V |
| VCCBAT | A3 | 1.2..3.0 V; without volatile-key security use a 1.5, 2.5 or 3.0 V supply | 3.90 V |
| GND | 102 balls | all to the ground plane | - |

DC input voltage on I/O: -0.5..3.6 V operating, 3.80 V absolute maximum.

## Carrier obligations

DS = CV-51002, PCG = PCG-01014-3.2, HB = CV-5V2. None of this is machine-enforced.

### Power

- VCCPD vs VCCIO (DS Table 4 note 4, PCG p. 19): VCCIO 3.3 V needs VCCPD 3.3 V; VCCIO 3.0 V needs VCCPD 3.0 V;
  VCCIO 2.5 V or lower needs VCCPD 2.5 V. Shared VCCPD (HB p. 5-19): banks 3B and 4A share `VCCPD3B4A`, banks 7A
  and 8A share `VCCPD7A8A`, 2A uses `VCCPD1A2A`, so 3B/4A and 7A/8A must sit in the same VCCPD class
  (e.g. VCCPD3B4A at 2.5 V allows 1.2..2.5 V on both; at 3.0 V both VCCIO must be 3.0 V).
- VCC: all VCC balls on one 1.1 V low-noise regulator, VCC on the power layers nearest the device (PCG pp. 16,
  44). VCCA_FPLL and VCC_AUX: 2.5 V low-noise supply through an isolation filter; may share a regulator with
  2.5 V VCCIO/VCCPD/VCCPGM only through a proper isolation filter (PCG pp. 17, 44). VCCBAT: may share the 2.5 V
  regulator through an isolation filter; a battery only when the volatile security key is used.
- The device does not leave POR unless VCCBAT is powered (DS Table 4 note 6, PCG p. 19).
- Low-noise switcher definition (PCG note 7): line regulation < 0.4 %, load regulation < 1.2 %. Table 4 limits
  are static; the dynamic budget comes from the PDN tool. Size rails with the Early Power Estimator; decoupling
  is board specific (PCG notes 2, 3); the sources give no capacitor values for this device.
- Every power ball needs its own breakout via; VCC must not share breakout vias (PCG note 6).
- Ramp: every supply strictly monotonic without plateaus; tRAMP 200 µs..100 ms with standard POR,
  200 µs..4 ms with fast POR (DS Table 4). POR delay 100..300 ms standard, 4..12 ms fast (DS Table 55).
- Sequencing (HB Figure 10-3, Table 10-1): for minimum current, ramp group 1 (VCC) to at least 80 % before
  group 2 (VCCPGM, VCCIO, VCCPD, VCCA_FPLL, VCC_AUX) starts; VCCBAT at any time; power VCCIO and VCCPD together.
  Otherwise transients up to 1000 mA / ~50 µs on VCCPD and 250 mA / ~200 µs on VCCIO can occur before
  configuration. Hot-socketing (HB p. 10-2) allows VCCIO, VCCPD and VCC in any order without damage; connect
  GND first. CONF_DONE and nSTATUS are not hot-socket protected and drive during power up/down.

### FPP x8 configuration from an external host (HB CV-52007 Table 7-2, Figure 7-6; PCG pp. 3-8)

- MSEL[4:0] = `11000` for FPP x8, standard POR, no compression, no design security: `MSEL4` (F3) and `MSEL3`
  (E5) tied directly to VCCPGM; `MSEL2` (A2), `MSEL1` (J6), `MSEL0` (L6) tied directly to GND. No pull
  resistors; do not drive MSEL from a processor (HB p. 7-2). Fast POR is `10100`. With compression the code
  is `11010`/`10110` and DCLK must run at 2x the byte rate (DS Table 57).
- `nCE` (G5): GND for a single device.
- `nCONFIG` (A4): driven directly by the host in a passive scheme (PCG p. 4).
- `nSTATUS` (H5) and `CONF_DONE` (K6): open-drain, 10 kΩ pull-up each to VCCPGM, both to the host.
  VCCPGM must meet the VIH of the FPGA and of the host; HB recommends powering all configuration I/O from
  VCCPGM.
- `DCLK` (V3): input from the host, up to 125 MHz (DS Table 58). Never floating; drive it high or low
  after configuration. Two DCLK falling edges after CONF_DONE goes high start initialization.
- DATA[7:0], all bank 3A: DATA0 = `AS_DATA0` (AB4), DATA1 = `AS_DATA1` (AB3), DATA2 = `AS_DATA2` (AA5),
  DATA3 = `AS_DATA3` (T4), DATA4 = `nCSO` (R4), DATA5 = `IO_3A_U7`, DATA6 = `IO_3A_R6`, DATA7 = `IO_3A_U8`.
  DATA[7:5] are powered by VCCPGM during configuration and by VCCIO3A as user I/O afterwards (HB Table 7-3).
  tDSU 5.5 ns, tDH 0 ns; tCFG (nCONFIG low) at least 2 µs; first DCLK at least 2 µs after nSTATUS high.
- `nCEO` (T22, `IO_5A_T22`): unconnected or user I/O for a single device; PCG lists a 10 kΩ pull-up to
  VCCPGM when used.
- VCCPGM for FPP may be 1.8, 2.5, 3.0 or 3.3 V (AS would need 3.0/3.3 V).

### JTAG (PCG pp. 6-7, HB Table 9-4)

All four pins are in bank 3A, powered by `VCCPD3A_W6`.

- `TCK` (V5): 1 kΩ pull-down to GND (internal 25 kΩ pull-down).
- `TMS` (P5), `TDI` (W5): 1..10 kΩ pull-up to VCCPD3A (internal 25 kΩ pull-ups). JTAG unused: 1 kΩ to VCCPD3A.
- `TDO` (M5): unconnected when unused. With VCCPD3A = 2.5 V driving a 3.3 V chain, a pull-up to 3.3 V on the
  receiving TDI may be needed against leakage.
- Permanent disable: TMS and TDI to VCCPD3A, TCK to GND, TDO open.

### Other dedicated pins and unused pins (PCG pp. 2-16)

- `RREF` (A1): its own 2.0 kΩ ±1 % to GND if any PLL is used, else GND directly; route away from aggressors.
- `VREFB<bank>N0`: VREF for voltage-referenced standards; unused, tie to that bank's VCCIO or to GND.
- RZQ_0 (AB13, 4A), RZQ_1 (T19, 5A), RZQ_2 (B11, 7A): 100 Ω or 240 Ω to GND for OCT calibration; unused
  and not I/O: reserve as output driving ground and connect to GND.
- Unused `CLK<n>p/n` and FPLL clock pins: tie to GND or leave unconnected (bias internally in Quartus).
- Unused CLKUSR (T8): reserve as output driving ground and connect to GND. Unused DEV_CLRn, DEV_OE,
  PR_REQUEST: GND. Unused DATA[15:5]: leave unconnected.
- Other unused user I/O, DIFFIO and DQ/DQS pins: "as defined in the Quartus Prime software".
- `DNU_B3`, `DNU_B4`, `DNU_E17`, `DNU_L9`: leave floating; not to power, GND or any signal.
- `NC_*`: do not drive signals in; leave floating unless designing for migration (below), when they may be
  tied to power, GND or a signal trace as the migration target needs.
- All GND balls to the ground plane. The sources give no rule for powering down an unused bank; the part
  requires every VCCIO/VCCPD ball.

## F23 migration (PT-5CEBA2/5/7/9 F484 tables against PT-5CEBA4)

| Density | User I/O | Ball changes from A4 |
| --- | --- | --- |
| A2 | 224 | none (same bank and function on every ball) |
| A5 | 240 | 32 NC become bank 7A I/O (A17 A18 A19 A20 A22 B17 B18 B20 B21 B22 C18 C19 C20 C21 D19 D21 D22 E19 E20 E21 E22 F18 F19 F20 F22 G20 G21 G22 H20 H21 J21 J22); bank 2A disappears: its 16 I/O, VCCIO2A (D4 J1 R1 Y4), VCCPD1A2A (E1 J2 R2) and VREFB2AN0 (W1) become NC |
| A7 | 240 | as A5, and NC V11, Y6 become DNU |
| A9 | 224 | bank 2A to NC as A5; only 16 NC become 7A I/O (B17 B18 B20 B21 C20 C21 D19 D21 E19 E21 F22 G21 G22 H21 J21 J22); V11, Y6 become DNU |

LVDS channel numbering differs in A5/A7 (96 and 176 balls keep their function but get another channel
name); all other balls keep bank, function, configuration and clock functions. A migration-ready carrier:
no bank 2A I/O for anything needed on A5..A9; leave V11 and Y6 floating (DNU on A7/A9); the 2A supply balls
may stay on their rails (NC may be tied to power). `evidence/pinout.json` (`f484_comparison`) lists all of it.

## Footprint

Altera 04R-00434-2.0 (and the identical 04R-00473-1.0 and 04R-00505-1.0): 484-pin FBGA, wire bond, MS-034
AAJ-1, D = E = 23.00 BSC, e = 1.00 BSC, ball b 0.50/0.60/0.70, A 1.70/1.85/2.00 mm, 22 x 22 full array,
A1 corner top left in the top view. The land is AN 114 Table 3, 1.00 mm wirebond: 0.38 mm NSMD copper
(SMD alternative 0.45 mm); AN 114 asks for a stencil opening between 0.38 and 0.45 mm. The footprint has
0.38 mm round lands with paste equal to the land, A1 at the top left (pad A1 at -10.5, -10.5 mm, columns to
+x, rows to +y), 23 x 23 mm fab outline, courtyard 1 mm outside the body. The NSMD solder-mask opening is not
encoded and follows the board rule. `height = 2.0 mm` is A max. No 3D model is bound.

## Unresolved

- The OPN-to-drawing assignment was not read: the Altera package-drawing index by orderable part number
  returned 403/404. 04R-00434/00473/00505 (A 2.00 max) were chosen; Altera also publishes 484-pin FBGA wire-bond
  outlines with A 2.15 and 2.40 max (04R-00243, -00247, -00416, -00418). All have the same D, E, e and b, so
  only `height` depends on it. That the F23 is wire bond (and so the 0.38 mm land) rests on the same drawings.
- Solder-mask opening, paste and assembly of the 0.38 mm land are not qualified with a fabricator.
- No `io_supply` is declared on user I/O and no input thresholds: VCCIO is a board choice per bank.
- No current limits: per-rail current comes from the Early Power Estimator for the design.
- Decoupling values, PDN target impedance and the SSN guidance (KDB rd10102013_979) were not read.
- PT-5CEBA9 has two F484 tables; the first was compared (both give the same function changes).
