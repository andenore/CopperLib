# 0603hp

Import `github.com/andenore/CopperLib/packages/parts/coilcraft/0603hp`.
Exports: `COILCRAFT_0603HP_R33XJRW`.

- `COILCRAFT_0603HP_R33XJRW`: Coilcraft 0603HP-R33XJRW, 330 nH ceramic-core
  chip inductor, 0603 (1608), +/-5 % (2 % and 3 % versions exist), from
  [0603HP Series, Documents 537-1/537-2, revised 08/08/22](https://www.coilcraft.com/getmedia/624a615f-2f4d-4200-95a6-61764a49bbc8/0603hp.pdf):
  inductance tested at 150 MHz, SRF 0.99 GHz typical, DCR 3.60 ohm max,
  Irms 260 mA (15 C rise from 25 C).
- Pins: `A` (1) and `B` (2); `dc_power_path = "A,B"` because it carries the
  transmitter bias.

The 0402HP series stops at 51 nH, so no 0402HP part gives 330 nH; the 0603HP
does. No 330 nH Coilcraft part already existed in CopperLib.

`footprints/Coilcraft_0603HP.kicad_mod` is authored from the page-1
recommended land pattern: 1.02 mm wide by 0.69 mm long lands with a 0.71 mm
gap. KiCad's L_0603_1608Metric differs from it.

## Board obligations

- Use: TX bias feed from 1.3 V into each AD9364 TX output. The bias current
  is well inside 260 mA; DCR drops at most 3.6 ohm times that current.
- The SRF is 0.99 GHz: above about 1 GHz the part is capacitive and its
  impedance falls, so it alone does not isolate the bias network from a
  70 MHz-6 GHz path. Place it at the transceiver pin with a short stub,
  decouple its supply end to ground right at the land, and verify the
  bias-tee loading on the TX path (simulation or measurement). A broadband
  conical inductor is the usual fix if the loading is too high.

Compact facts and the source hash are in `evidence/source.json`; the PDF is in
the ignored `cache/sdr-rf/`.
