# ag5400

Import `github.com/andenore/CopperLib/packages/parts/silvertel/ag5400`.
Exports: `Ag5405`.

- `Ag5405`: Silvertel isolated IEEE 802.3at (PoE+, class 4) powered-device module
  with a 5 V output: 5.1 A continuous (25.5 W), 30 W peak, 91.5 % peak efficiency,
  40 mVp-p typical ripple at full load, no minimum load, 1500 V impulse isolation.
  Source: [Ag5400 datasheet V1.3, November 2023](http://silvertel.com/images/datasheets/Ag5400-datasheet-high%20Efficiency-30W-Power-Over-Ethernet-Plus-Module-PoE+PD.pdf),
  Table 2, Figures 3, 12, 13 and 14 and section 8. The Ag5412 and Ag5424 share the
  package and pins but are not exported.

`footprints/Ag5400_SIL.kicad_mod` is authored from Figure 14: ten 0.64 mm square
pins, six at 2.54 mm pitch, a 30.48 mm gap, then four at 2.54 mm; 1.1 mm holes as
recommended. The 1.9 mm land is a library choice. The origin is pin 1. An
all-layer copper keepout covers the Figure 12 isolation barrier, 15.3 to 42.1 mm
from pin 1.

## Board obligations

- Two bridge rectifiers between the magnetics' centre taps and VIN_P / VIN_N.
- At least 470 uF across VDC_P / VDC_N, placed at the output pins (Figure 3,
  section 8). Below 0 C ambient use a polymer capacitor that keeps its ESR.
- Connect both VDC_N pins. Leave pins 4, 5 and 6 unconnected.
- AT_DET is on the input side of the barrier; take it across with an opto-coupler.
- Nothing but the opto-coupler may cross the isolation barrier, on any layer.
  The board also owns creepage between the cable side and the output side
  outside the module.
- Full output needs at least 42.5 V at the module input (section 8, note 2).
- Figure 13 gives an optional input EMC filter (six MPZ2012S102A beads,
  2 x 4.7 nF 2 kV across the barrier, 10 nF 100 V at the input).

## Open points

- Figure 14 does not fix which side of the pin row the 9 mm and 10.5 mm
  keep-out portions are on relative to pin 1. The courtyard is 10.5 mm on both
  sides until checked against Silvertel's STEP file or a module.
- No 3D model is bound; the generated body uses the 14 mm seated height.
- Thermal derating, EMC and conducted output noise are not qualified here.

Compact facts and the source hash are in `evidence/source.json`; the PDF is in
the ignored `cache/silvertel/`.
