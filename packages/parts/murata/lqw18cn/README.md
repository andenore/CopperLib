# lqw18cn

Import `github.com/andenore/CopperLib/packages/parts/murata/lqw18cn`.
Exports: `MURATA_LQW18CNR33J00D`.

- `MURATA_LQW18CNR33J00D`: 330 nH wire-wound ferrite-core RF choke, 0603
  (1608), +/-5 %, from Murata's product data sheet LQW18CNR33J00# (last updated
  2020-05-08, a distributor's copy): DCR 0.25 ohm max, 630 mA rated current
  (temperature rise), SRF 600 MHz min, -40 to +85 C.
- Pins: `A` (1) and `B` (2); `dc_power_path = "A,B"`.

`footprints/Murata_LQW18CN.kicad_mod` follows the reflow lands of Murata's
reference drawing JLF243A-0196-01, section 12.1: 0.86 mm gap, 2.00 mm over both
lands, 0.80 mm wide. That drawing covers the LQW18CN_L0 grade of the same series
and case; the 00 grade's own drawing was not available.

## Board obligations

- Ambient limit is 85 C, before self-heating.
- The impedance chart ends at 3 GHz, at about 1.1 kohm and falling. Above that
  the choke is not characterised: measure the loading of an RF line that uses it
  to 6 GHz. Place it at the line with a short stub and decouple its supply end.
- The data sheet copy is from 2020: confirm the part is still in production.

Compact facts and the source hashes are in `evidence/source.json`.
