# sn74lvc1gu04

Import `github.com/andenore/CopperLib/packages/parts/ti/sn74lvc1gu04`.
Exports: `SN74LVC1GU04DBVR`.

Single unbuffered inverter (Y = not A), DBV five-pin SOT-23, 3000-piece reel.
Source: [TI SCES215Y, revised December 2017](https://www.ti.com/lit/ds/symlink/sn74lvc1gu04.pdf),
SHA-256 `09883f3753c1bb6eb8e749a813e03456056de7ab8d0880784ef3d435ae93fc58`.

| Pin | Name | p3 function |
| --- | --- | --- |
| 1 | `NC` | not connected (no internal connection) |
| 2 | `A` | input |
| 3 | `GND` | ground |
| 4 | `Y` | output |
| 5 | `VCC` | positive supply |

Footprint `Package_TO_SOT_SMD:SOT-23-5`; review it against DBV0005A (pp39-41).

## Facts

- VCC 1.65-5.5 V; VI 0-5.5 V at any valid VCC (overvoltage tolerant); VO 0 to
  VCC; TA -40 to +125 C (p5).
- Absolute maxima (p5): VCC and VI -0.5 to 6.5 V; VO -0.5 V to VCC + 0.5 V;
  IO +/-50 mA; +/-100 mA through VCC or GND; TJ 150 C.
- Unbuffered thresholds: VIH 0.75 x VCC, VIL 0.25 x VCC (p5). ICC 10 uA max
  static, CI 7 pF typ (p6); tpd 1.1-3.0 ns at 3.3 V (p7).
- Oscillator use: p10 (8.3.6) and p11 (9.1) say the unbuffered inverter is
  commonly used in oscillator circuits because of its lower gain. Figure 5
  (p11) is a Pierce crystal oscillator with RF ~2.2 Mohm from Y to A, RS
  ~1 kohm at Y, C1 = C2 ~32 pF, a 16 pF crystal, followed by an SN74LVC1G14
  Schmitt buffer into 50 pF. TI states this section is not part of the
  component specification. The sheet gives no figure for supply current when
  self-biased in the linear region; Figure 6 (p12) only plots ICC against
  frequency.

## Board obligations (squaring a clipped sine)

- 0.1 uF VCC bypass as close to the pin as possible (p12).
- Bias A at its own switching point with a feedback resistor from Y to A
  (Figure 5 uses ~2.2 Mohm) and feed the signal through a series capacitor;
  A must not be DC-coupled to a source with its own bias.
- The self-biased stage draws class-A current that the sheet does not specify;
  measure it and the output duty cycle on the prototype. Follow with a Schmitt
  buffer if edges or duty cycle need it, as Figure 5 does.
- Leave NC open. Y drives through a series resistor (Figure 5: ~1 kohm in the
  oscillator; board choice when squaring).

`evidence/source.json` holds the compact facts; the PDF is in the ignored
`cache/sdr-clock/pdf/sn74lvc1gu04.pdf`.
