# w25q32jv

Import `github.com/andenore/CopperLib/packages/parts/winbond/w25q32jv`.
Exports: `W25Q32JVSSIQ`.

- `W25Q32JVSSIQ`: Winbond 32 Mbit (4 MB) 3 V serial NOR flash. Supports standard,
  dual and quad SPI at up to 133 MHz. Package is SOIC-8 208 mil (SS), industrial
  -40 to +85 C. VCC is 2.7 to 3.6 V (3.0 V minimum for 133 MHz), with an absolute
  maximum of 4.6 V.
  Source: [W25Q32JV data sheet Revision K, April 28, 2026](https://www.winbond.com/resource-files/W25Q32JV%20RevK%2004272026%20Plus.pdf),
  sections 3.1/3.2 (pins), 9.1/9.2 (ratings), 10.2 (SOIC 208 mil outline) and
  11 (ordering).

The "Q" ordering suffix ships with QE = 1 fixed. Pin 3 is therefore IO2 and pin 7
is IO3: the /WP and /HOLD functions are not available. The pin names keep both
data-sheet functions (`WP_N_IO2`, `HOLD_N_IO3`).

The footprint is KiCad's `Package_SO:SOIC-8_5.23x5.23mm_P1.27mm`, whose
description cites this data sheet. A consumer needs
`footprint-library Package_SO github.com/KiCad/kicad-footprints/Package_SO.pretty`.

## Board obligations

- /CS must track VCC during power-up and power-down. A pull-up from /CS to VCC is
  the data sheet's suggested way to do this.
- Wait tVSL (20 us) after VCC reaches its minimum before the first instruction.
- IO2 and IO3 have no /WP or /HOLD function on this part. If the host uses only
  single or dual SPI, do not leave them floating: tie them high with pull-ups, or
  drive them.
- Fit a 100 nF decoupling capacitor at VCC (a CopperLib convention; the data
  sheet does not specify a value).
- No input may exceed VCC + 0.4 V (absolute maximum).

## Open points

- Lifecycle was not confirmed on a Winbond product page. Revision K still lists
  W25Q32JVSSIQ as a valid part number.

Compact facts and the source hash are in `evidence/source.json`. The PDF is in
the ignored `cache/sdr-power/dl2/`.
