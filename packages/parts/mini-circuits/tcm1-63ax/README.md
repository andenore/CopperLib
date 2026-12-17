# tcm1-63ax

Import `github.com/andenore/CopperLib/packages/parts/mini-circuits/tcm1-63ax`.
Exports: `TCM1_63AX_PLUS` (orderable as `TCM1-63AX+`; "+" is the RoHS suffix).

- `TCM1_63AX_PLUS`: Mini-Circuits 1:1 RF transformer used as a balun, 50 ohm,
  10 to 6000 MHz, top-hat case DB1627. Source: [data sheet REV. C, ECO-022395
  (251120)](https://www.minicircuits.com/pdfs/TCM1-63AX+.pdf), page 1
  (specifications, ratings, configuration K), page 2 (pins, outline, land
  pattern PL-364) and page 3 (typical data).
- Pins: `PRI_DOT` (3, unbalanced port), `PRI_GND` (2, primary return and
  ground), `SEC_DOT` (6) and `SEC` (4) balanced, `NC_1` (1) and `NC_5` (5)
  not used.
- Insertion loss 1.3 dB typical, 2.5 dB max; amplitude unbalance 0.5 dB and
  phase unbalance 8 degrees typical (10-6000 MHz). RF power 0.2 W, DC current
  30 mA max, -40 to +85 C.
- Footprint: KiCad `RF_Mini-Circuits:Mini-Circuits_DB1627` (pinned
  kicad-footprints 7ebfa6b): 0.76 x 1.65 mm pads at 1.27 mm pitch, rows
  4.83 mm overall, the same as PL-364. Consumers map `RF_Mini-Circuits` to
  `github.com/KiCad/kicad-footprints/RF_Mini-Circuits.pretty` in `copper.mod`.

## Single balun versus the two-band scheme (70 MHz-6 GHz)

The bladeRF 2.0 micro chain uses, per direction, a 3-6 GHz balun on the
AD9364 "A" port and a wideband transformer on the "B" port, joined by a
SKY13374-397LF SPDT. TCM1-63AX+ covers the whole band alone.

| Path | 70-100 MHz | 1 GHz | 2-3 GHz | 4-5 GHz | 6 GHz |
| --- | --- | --- | --- | --- | --- |
| TCM1-63AX+, typical IL | 1.65-1.70 dB | 1.40 dB | 1.29-1.49 dB | 1.16-1.20 dB | 1.80 dB |
| TCM1-63AX+, amplitude / phase unbalance (typ) | 0.07 dB / 1.3 deg | 0.46 dB / 8.0 deg | 0.36-0.57 dB / 11.0 deg | 0.28-0.96 dB / 5.2-8.8 deg | 1.39 dB / 0.6 deg |
| XFM-3001-1UH + switch (B port) | < 2 dB spec + 0.35 dB typ | < 2 dB + 0.35 dB | < 2 / < 3 dB + 0.45-0.5 dB | out of band | out of band |
| HHM1595A1 + switch (A port) | out of band | out of band | 3 GHz: <= 1.5 dB max + 0.5 dB | <= 1.5 dB max + 0.8 dB typ | <= 1.5 dB max + 0.8 dB typ |

Balance: HHM1595A1 is specified to +/-2.5 dB and +/-20 degrees; the
XFM-3001-1UH plots show about -0.75 to +0.27 dB and 174 to 185 degrees up to
3 GHz. TCM1-63AX+ stays within 1.39 dB and 11 degrees typical over the band.

**Recommendation:** one TCM1-63AX+ per direction, without the SPDT. Its
typical loss (1.2-1.8 dB) is at or below the two-band paths once the switch's
0.35-0.8 dB is added, its balance is far inside HHM1595A1's limits, and it
removes the switch, its control lines and the NRND HHM1595A1. What it costs:
a 1:1 (50 ohm differential) secondary instead of HHM1595A1's 1:2 (100 ohm),
slightly worse low-band phase balance than the XFM-3001-1UH (up to 11 versus
about 6 degrees), 0.2 W power and 30 mA DC limits, and a 4 mm tall part.
Check the AD9364 port impedances against ADI's reference before committing;
that comparison was not done here.

XFM-3001-1UH (MiniRF "XFM3001" on Nuand's schematic; 5-3000 MHz, 1:1,
package S03, [data sheet](https://minirf.com/wp-content/uploads/2026/09/XFM-3001-1UHDS.pdf))
was not found at DigiKey or Mouser (RFMW lists it with no stock), so it is
not delivered. TCM1-63AX+ is the selected B-port equivalent if the two-band
scheme is kept; Mini-Circuits TC1-1-13M+ (4.5-3000 MHz, 1:1) is the closer
low-band match but is not packaged here.

## Board obligations

- Ground pin 2 with several vias at the land; PL-364 uses ten 0.015 in vias
  and a continuous bottom ground under the part. Leave pins 1 and 5 open.
- The winding DC paths of configuration K are not tabulated. Measure or
  confirm them before feeding a transceiver bias through the secondary; with
  a DC-grounded secondary, put DC blocks between SEC/SEC_DOT and the
  transceiver pins. Never exceed 30 mA DC.
- PL-364's 0.044 in traces assume Rogers RO4350B 0.020 in; recompute line
  widths for the board's stackup.

Compact facts, typical data and the source hash are in `evidence/source.json`;
the PDF is in the ignored `cache/sdr-rf/`.
