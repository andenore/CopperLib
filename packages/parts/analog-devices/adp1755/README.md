# adp1755

Import `github.com/andenore/CopperLib/packages/parts/analog-devices/adp1755`.
Exports: `ADP1755ACPZ`.

- `ADP1755ACPZ`: Analog Devices 1.2 A adjustable low-dropout regulator. Input
  1.6 to 3.6 V (absolute maximum 4.0 V), output 0.75 to 3.3 V. Dropout is 105 mV
  typical and 200 mV maximum at 1.2 A (VOUT of at least 1.8 V). Noise is 23 uV rms
  at 0.75 V out. PSRR is 65 dB at 10 kHz and 54 dB at 100 kHz. It has a
  power-good output, programmable soft start and a 16-lead 4 x 4 mm LFCSP
  (CP-16-23). The orderable reel is ADP1755ACPZ-R7.
  Source: [ADP1754/ADP1755 data sheet Rev. G](https://www.analog.com/media/en/technical-documentation/data-sheets/ADP1754_1755.pdf),
  Figure 3 and Table 5 (pins), Table 3 (absolute maximum), Table 1
  (specifications), Table 2 (capacitors) and outline CP-16-23.

The footprint is KiCad's `Package_CSP:LFCSP-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm`.
It has the same 4 x 4 mm body, 0.65 mm pitch and 2.1 mm square exposed pad as
CP-16-23. A consumer needs
`footprint-library Package_CSP github.com/KiCad/kicad-footprints/Package_CSP.pretty`
in its `copper.mod`.

## Board obligations

- Connect all five VIN pins (1, 2, 3, 15, 16) to the input and all five VOUT pins
  (10 to 14) to the load.
- Output: VOUT = 0.5 V x (1 + R1 / R2). R1 runs from VOUT to ADJ and R2 from ADJ
  to GND, with R2 below 60 kOhm. Place the divider close to the load.
- CIN and COUT must each be at least 3.3 uF effective after DC bias and
  temperature derating; 4.7 uF is recommended. Use X5R or X7R with ESR between
  1 mOhm and 100 mOhm, placed close to VIN/GND and VOUT/GND.
- SS: tSS = 0.5 V x CSS / 0.9 uA, so 10 nF gives 5.2 ms. Leave SS open for the
  internal 200 us start. Place CSS close to the pin.
- PG is open drain; pull it up to VIN.
- Solder the exposed pad (pin 17, internally ground) to a ground plane with vias.
  The 42 C/W theta-JA assumes 6400 mm2 of copper.
- The load must draw at least 500 uA.
- Pin 8 has no internal connection.

## Open points

- PSRR at 1 MHz is only given in graphs (Figures 20 to 23), so it has not been
  transcribed.
- The data sheet has no land pattern. KiCad's footprint is an ADI CP-16 pattern
  taken from another ADI data sheet; it has not been checked against an ADI
  CP-16-23 land drawing.

Compact facts and the source hash are in `evidence/source.json`. analog.com
refuses scripted downloads, so the PDF was read and hashed in a browser and is
not cached locally.
