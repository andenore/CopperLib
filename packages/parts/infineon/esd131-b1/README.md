# esd131-b1

Import `github.com/andenore/CopperLib/packages/parts/infineon/esd131-b1`.
Exports: `ESD131_B1_W0201`.

- `ESD131_B1_W0201`: Infineon one-line bidirectional ESD protection in
  SG-WLL-2-3 (0.58 x 0.28 x 0.15 mm, 0201), from the [ESD131-B1-W0201 data
  sheet v2.2 (2025-07-29)](https://www.infineon.com/assets/row/public/documents/30/49/infineon-esd131-b1-w0201-datasheet-en.pdf):
  +/-5.5 V working voltage, line capacitance 0.23 pF typical / 0.35 pF max at
  1 MHz and 0.20 pF typical at 2.5 GHz, series inductance below 0.1 nH,
  +/-20 kV IEC 61000-4-2, 13.8 V clamping at 16 A TLP, 1 nA leakage.
  Infineon lists it as Active and preferred (2026-12-03).
- Pins: `IO` (1) and `RETURN` (2); the device is symmetric.

It replaces the Infineon ESD0P8RFL of the bladeRF 2.0 micro chain, which
infineon.com lists as **END OF LIFE**. The ESD0P8RFL is an anti-parallel
diode pair in TSLP-4-7 with 0.8 pF line capacitance at 1 GHz, so the
ESD131-B1-W0201 also loads a 6 GHz line about four times less (0.20 versus
0.8 pF). Other candidates were rejected: ESD101-B1-02EL (already in
CopperLib) and ESD103-B1-02ELS are "not for new design"; the active
ESD103-B1-02EL has no data sheet of its own on infineon.com.

`footprints/Infineon_WLL-2-3.kicad_mod` is authored from Infineon's
[SG-WLL-2-3 package page](https://www.infineon.com/package/SG-WLL-2-3)
footprint drawing: two 0.22 x 0.30 mm non-solder-mask-defined lands, centres
0.185 mm either side of the package centre, and the 0.18 x 0.25 mm (R0.09)
paste apertures for stencils thinner than 0.08 mm as separate paste pads.

## Board obligations

- Use it only on DC-free RF lines: the device snaps back to a 1.9 V holding
  voltage (data sheet note 1, AN525), so a DC source that can supply 25 mA
  could hold it on. In the SDR chain it sits between the switch and the
  470 pF DC block, where there is no DC.
- Place it at the connector side of the line, RETURN straight into a ground
  via; keep the stub from the RF line to IO as short as the land allows.
- The 0201 wafer-level package needs a fine-pitch stencil and assembly review.

Compact facts and the source hashes are in `evidence/source.json`; the PDFs
are in the ignored `cache/sdr-rf/`.
