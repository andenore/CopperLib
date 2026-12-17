# hhm1595a1

Import `github.com/andenore/CopperLib/packages/parts/tdk/hhm1595a1`.
Exports: `HHM1595A1`.

- `HHM1595A1`: TDK multilayer balun, 3000 to 8000 MHz, 50 ohm unbalanced to
  100 ohm balanced (1:2 impedance), 2.0 x 1.25 x 0.95 mm (EIA 0805), six side
  terminals. Source: [HHM1595A1 catalog, 20150419](https://product.tdk.com/system/files/dam/doc/product/rf/rf/balun/catalog/rf_balun_hhm1595a1_en.pdf),
  page 2 (dimensions, terminal functions, recommended land pattern) and page 3
  (electrical characteristics).
- Pins: `UNBAL` (1), `GND_2` (2), `BAL_3` (3), `BAL_4` (4), `GND_5` (5),
  `NC` (6). The catalog does not say which balanced terminal is in phase with
  the unbalanced port.
- Over 3000-8000 MHz: insertion loss 1.5 dB max, unbalanced return loss 8 dB
  min, amplitude balance 0 +/-2.5 dB, phase balance 180 +/-20 degrees,
  -40 to +85 C. The catalog's typical curves are images; no typical values
  are recorded.
- Lifecycle: the TDK product center lists it as **Production (NRND)** with
  recommended alternate "Contact" (2026-12-03). It is still orderable but not
  for new designs; see the TCM1-63AX+ package for the single-balun option.

`footprints/TDK_HHM1595A1_2012.kicad_mod` is authored from the page-2
recommended land pattern: six 0.30 x 0.80 mm lands, 0.65 mm pitch (0.35 mm
gaps), 0.50 mm between the rows. Pin 1 is at -x/+y; terminals 1-2-3 run along
one long side and 4-5-6 back along the other.

## Board obligations

- Connect both GND terminals with their own vias to the ground plane right at
  the lands. Leave pin 6 unconnected.
- The catalog states no DC path, DC current or power rating. Until the
  balanced-port DC behaviour is measured or confirmed by TDK, do not pass a
  transceiver bias current through this part: bias the transceiver pins
  through chokes on the transceiver side and put DC-blocking capacitors
  between those pins and BAL_3/BAL_4 unless the balun is shown to be DC-open.
- The balanced side is 100 ohm differential; route it as a coupled pair to
  the transceiver and the unbalanced side as 50 ohm.

## Open points

- Data sheet copy: product.tdk.com refuses non-browser downloads, so the PDF
  was read and hashed in the built-in browser and is not in `cache/`.
- No manufacturer reference layout or S-parameter review was done here (TDK
  offers S-parameters on the product page).

Compact facts and the source hash are in `evidence/source.json`.
