# adf4002

Import `github.com/andenore/CopperLib/packages/parts/analog-devices/adf4002`.
Exports: `ADF4002BCPZ`.

- `ADF4002BCPZ`: Analog Devices phase detector / frequency synthesizer (14-bit R,
  13-bit N, 104 MHz PFD, programmable charge pump) in the 20-lead 4 x 4 mm LFCSP
  CP-20-6. Orderable as `ADF4002BCPZ`, `ADF4002BCPZ-RL` or `ADF4002BCPZ-RL7`.
  Source: [ADF4002 data sheet Rev. D](https://www.analog.com/media/en/technical-documentation/data-sheets/ADF4002.pdf),
  Table 1 (p3), Table 3 (p5), Figure 4 and Table 5 (p6), latch maps (p9-16),
  Figure 21 (p17), CSP PCB guidelines (p18), Figure 25 and ordering guide (p19).

Pins: `CPGND` 1, `AGND_2` 2, `AGND_3` 3, `RFINB` 4, `RFINA` 5, `AVDD_6` 6,
`AVDD_7` 7, `REFIN` 8, `DGND_9` 9, `DGND_10` 10, `CE` 11, `CLK` 12, `DATA` 13,
`LE` 14, `MUXOUT` 15, `DVDD_16` 16, `DVDD_17` 17, `VP` 18, `RSET` 19, `CP` 20,
`EP` 21 (exposed pad). Table 5 gives the AVDD, AGND, DGND and DVDD pin pairs one
name each but states no internal join, so each land is a separate pin to route.

`footprints/ADI_CP-20-6_LFCSP_4x4mm_EP2.2mm.kicad_mod` is authored from Figure 25
and the p18 rules: lead lands 0.70 x 0.30 mm (0.1 mm longer and 0.05 mm wider
than the 0.60 x 0.25 mm package land) centred 1.70 mm from the package centre;
a 2.20 mm thermal land (>= the 2.10 mm nominal exposed pad, keeping the 0.25 mm
p18 clearance to the inner pad edges); paste on the thermal land as four 0.85 mm
windows on 1.10 mm pitch (a library choice, about 60 %). The pinned KiCad
library has no 4 x 4 mm 20-pin QFN with a 2.1-2.2 mm pad.

## Board obligations

- AVDD = DVDD, 2.7 V to 3.3 V (absolute maximum 3.6 V); decouple each AVDD
  and DVDD pin at the pin. VP (charge-pump supply) is AVDD to 5.5 V.
- Connect the exposed pad and CPGND/AGND/DGND to ground. Thermal vias in the
  pad, if used, on a 1.2 mm grid, 0.3-0.33 mm drill, plugged (p18).
- `RSET` to CPGND sets ICP max = 25.5 V / RSET; RSET 3.0 kohm to 11 kohm
  (5.1 kohm gives 5 mA; Figure 21 uses 10 kohm). The pin sits at 0.66 V.
- `CP` drives an external loop filter whose output is the VCO/VCXO tuning
  voltage. The filter is not designed here; Rev. D points to ADIsimPLL. CP
  three-states when CE is low or on power-down, so a DAC can hold the tuning
  node while the PLL is off. CP swings 0 V to VP: with a VCTCXO whose control
  input is limited (the AST3TDA's is 0 V to 3.3 V absolute), keep VP at the
  oscillator's limit or clamp the filter output.
- `RFINA` is the divided input (here the 38.4 MHz VCTCXO): 5 MHz to 400 MHz at
  -10 dBm to 0 dBm, ac-coupled. A full-swing CMOS clock must be attenuated and
  ac-coupled; RFINA to RFINB is limited to +/-600 mV. Decouple `RFINB` to
  ground (typically 100 pF; Figure 21 uses 100 pF and a 51 ohm termination).
- `REFIN` (external reference, e.g. 10 MHz): CMOS input, threshold VDD/2,
  100 kohm dc, 10 pF, 0.8 V p-p to VDD, biased at AVDD/2 when ac-coupled.
  Table 1 specifies 20 MHz to 300 MHz; below 20 MHz the slew rate must exceed
  50 V/us, so a 10 MHz sine reference needs squaring or enough amplitude.
  REFIN, RFINA and RFINB must stay within -0.3 V to VDD + 0.3 V.
- Serial port: 24-bit words, MSB first, clocked on CLK rising edges (20 MHz
  max); LE rising edge loads the latch chosen by C2, C1 (DB1, DB0): 00 R
  counter, 01 N counter, 10 function, 11 initialization. After power-up write
  all four latches. VIH >= 1.4 V, VIL <= 0.6 V, so 1.8 V logic drives it.
- Set the phase-detector polarity bit in the function/initialization latch
  (p16) to match the oscillator's tuning slope (positive for the AST3TDA).
- `MUXOUT` gives lock detect, scaled RF or scaled reference. Analog lock detect
  is open drain and needs about 10 kohm pull-up. It may be left open.

## Open points

- Loop-filter values, reference-level conditioning and RFIN attenuation are
  board work. The land pattern needs assembly review.

Compact facts and the source hash are in `evidence/source.json`; the PDF is in
the ignored `cache/sdr-clock/`.
