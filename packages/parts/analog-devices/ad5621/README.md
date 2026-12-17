# ad5621

Import `github.com/andenore/CopperLib/packages/parts/analog-devices/ad5621`.
Exports: `AD5621BKSZ`.

- `AD5621BKSZ`: Analog Devices 12-bit nanoDAC with SPI input in the 6-lead SC70
  (KS-6), B grade (+/-1 LSB INL, -40 to +125 C). Orderable as
  `AD5621BKSZ-REEL7` or `AD5621BKSZ-500RL7`.
  Source: [AD5601/AD5611/AD5621 data sheet Rev. I](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5601_5611_5621.pdf),
  Table 2 (p3-4), Table 4 (p5), Figure 3 and Table 5 (p6), serial interface and
  power-down (p14-16), Figure 54 KS-6 outline (p20), ordering guide (p21).

Pins: `SYNC_N` (1), `SCLK` (2), `SDIN` (3), `VDD` (4), `GND` (5), `VOUT` (6).

Footprint: KiCad `Package_TO_SOT_SMD:SOT-363_SC-70-6`; its 0.65 mm pitch,
2.0 x 1.25 mm body and pin order match Figure 54 and Figure 3. No 3D model is
bound; the generated body uses the 1.10 mm maximum height.

## Board obligations

- VDD is both supply and DAC reference: 2.7 V to 5.5 V (absolute maximum 7 V).
  VOUT = VDD x D / 4096, rail to rail, so reference noise on VDD appears on VOUT.
  Use a quiet rail. Decouple VDD at the pin; the layout section (p19) uses
  10 uF in parallel with 0.1 uF, the 0.1 uF right at the device.
- Digital inputs must stay within -0.3 V to VDD + 0.3 V. At VDD = 2.7 V to 3.6 V
  the thresholds are VINH >= 1.4 V and VINL <= 0.6 V, so 1.8 V logic drives it.
- SPI frame: 16 bits, MSB first, clocked on SCLK falling edges (30 MHz max)
  while `SYNC_N` is low. DB15..DB14 = PD1..PD0, DB13..DB2 = D11..D0,
  DB1..DB0 don't care. The DAC updates after the 16th falling edge; raising
  `SYNC_N` earlier aborts the write. PD1..PD0: 00 normal, 01 1 kohm to GND,
  10 100 kohm to GND, 11 three-state.
- Power-on output is 0 V. When it trims a VCTCXO, the oscillator starts at its
  lowest control voltage until software writes a code.
- VOUT is stable into 470 pF unloaded or 1000 pF with 2 kohm. Any RC filter on
  the control-voltage node belongs to the board.

Compact facts and the source hash are in `evidence/source.json`; the PDF is in
the ignored `cache/sdr-clock/`.
