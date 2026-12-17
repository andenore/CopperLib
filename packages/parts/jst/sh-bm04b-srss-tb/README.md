# sh-bm04b-srss-tb

Import `github.com/andenore/CopperLib/packages/parts/jst/sh-bm04b-srss-tb`.
Exports: `JST_BM04B_SRSS_TB`.

- `JST_BM04B_SRSS_TB`: JST SH series header, 1.0 mm pitch, 4 circuits, top entry
  (vertical), SMT.
  - Rated 1 A AC/DC (AWG #28) and 50 V AC/DC, -25 to +85 C, 500 VAC withstand.
  - Height is 4.25 mm and the body is 6.0 mm wide.
  - Mates with the SHR-04V-S housing.
  Source: [JST eSH catalogue](https://www.jst-mfg.com/product/pdf/eng/eSH.pdf),
  page 1 (specifications) and page 3 (header drawing, BM04B-SRSS-TB row).

Pins `P1`..`P4` are the circuit numbers. `MP` names both reinforcement lands.
The footprint is KiCad's
`Connector_JST:JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical`, which cites the
same catalogue. A consumer needs
`footprint-library Connector_JST github.com/KiCad/kicad-footprints/Connector_JST.pretty`.

## Board obligations

- Raspberry Pi CM5 fan: the CM5 IO Board uses this header as J14 with the
  pinout 1 = +5 V, 2 = PWM, 3 = GND, 4 = TACHO. Match it so the official CM5
  case fan plugs straight in.
  - PWM comes from the CM5 fan PWM pin; TACHO goes back to the CM5 tach input.
    Check the CM5 data sheet for whether TACHO needs a pull-up on the carrier;
    that was not checked here.
  - When the CM5 shuts down its PWM stops, and some fans then run at full
    speed (CM5IO data sheet, section 3.5). To stop the fan with the board,
    feed pin 1 from a switched 5 V rail, as the CM5IO does with its USB VBUS
    switch (U6).
- Solder both MP lands. They carry no circuit.
- 1 A per contact is ample for a 5 V fan.

## Open points

- The catalogue does not include a PC-board layout for the SH header. The
  KiCad land sizes and MP positions have not been checked against a JST
  drawing; only the 1.0 mm pitch and the 3.0 mm A dimension were checked.

Compact facts and the source hash are in `evidence/source.json`. The PDF is in
the ignored `cache/sdr-power/dl2/`.
