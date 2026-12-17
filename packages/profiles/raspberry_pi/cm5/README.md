# Raspberry Pi CM5 carrier interfaces

Source-backed **carrier connector and mechanical definitions**, not an active
BCM2712/RP1 device model or a qualified production bundle. Two 100-pin 0.4 mm
receptacles are separate soldered BOM items; the CM5 is a separately purchased
plug-in module. Every name comes from the CM5 datasheet, never from the CM4
package: do not mix the two packages on one module position.

```copper
import cm5 "github.com/andenore/CopperLib/packages/profiles/raspberry_pi/cm5";
component J1: cm5.CM5_GPIO_SOCKET { value = "10164227-1001A1RLF"; }
component J2: cm5.CM5_HS_SOCKET { value = "10164227-1001A1RLF"; }
mechanical {
    use cm5.CM5Mounting as module { gpio = J1; high_speed = J2; }
}
```

The profile intentionally has **no carrier outline**. It exports four NPTH
holes and two exact pad-1 poses. Its canonical board coordinates place the
40 x 55 mm module envelope at x=10..50, y=10..65 mm, antenna end at y=65: the
same datum as the CM4 profile. No use-site transform is implemented yet.

## Receptacle

The parts are **Amphenol `10164227-1001A1RLF`** (BergStak 0.4 mm, 100 contacts),
the receptacle the CM5 datasheet names for 1.5 mm stacking with no clearance
under the module. The datasheet's other variant is `10164227-1004A1RLF`:
4.0 mm stacking, 2.5 mm clearance, 7.44 mm mounted height instead of 4.94 mm.
This package models the 1.5 mm part only; the keepouts assume it.

Amphenol drawing 10164227 rev C (sheets 1 and 4, read from renders):

- 0.3 A on all contacts simultaneously, 30 V AC, 90 mohm max contact
  resistance. Receptacle 1.45 mm high, mated 1.5 +/-0.15 mm with the 1.15 mm
  plug (the 1004 part: 3.9 mm, mated 4.00 mm, same rating and land pattern).
- Recommended land pattern: 0.20 mm lands on 0.40 mm pitch over 19.60 mm,
  2.38 mm between inner land ends, 3.78 mm over outer ends: 0.70 mm lands on
  3.08 mm row centres. That equals the footprint file at nominal, and all 200
  land centres of the CM5IO revision 2 footprint coincide with it.

The footprint file is the reviewed land pattern of the CM4 package, byte for
byte, and keeps its `Hirose_DF40C-100DS-0.4V` library and file name. Only its
lands were compared with the Amphenol drawing; courtyard, fabrication outline
and paste openings are the DF40C ones (Amphenol body 22.60 x 3.38 mm,
recommended stencil 120 um with 80 % opening).

**Open current issue.** The CM5 datasheet says the connectors "changed brand
and have been tested to higher currents", but the Amphenol drawing still rates
0.3 A per contact: six 5 V contacts give 1.8 A, below the 2.5 A supply design
figure of appendix B.3 and the 5 A USB-PD case. Product specification
GS-12-1404 was not retrieved. Treat the six-contact 5 V path as following
Raspberry Pi's reference design, not as covered by a published rating.

## Electrical contract

- Each socket has exactly 100 distinct pins, locally numbered 1..100.
  CM5 pins 101..200 map to socket J2 numbers 1..100: USB_N=3, USB_P=5.
- Names follow datasheet Table 4. `GND_107` is CM5 pin 107 / J2 pad 7;
  `V5_77`, `V3V3_84`, `V1V8_88` follow the CM4 package style. A `-` in a
  datasheet name becomes `_` (`USB3-0-RX_N` is `USB3_0_RX_N`). Table 4 spelling
  wins where the datasheet text or the CM5IO symbol differs: `PWR_Button`
  (PWR_BUT), `PMIC_Enable` (PMIC_EN), `nRPIBOOT` (nRPI_BOOT), `PCIE_nWAKE`,
  `PCIe_CLK_nREQ`, `CC1`/`CC2` (section 2.12.1 says CC0/CC1), `USB_N`/`USB_P`.
- All 51 grounds, all six 5 V contacts and GPIO_VREF are required. The CM5
  table has no reserved contacts, so nothing is `do_not_connect`.
- Other contacts are optional and passive because these parts are sockets, not
  the active CM5. ERC does not check GPIO mux, firmware, direction, timing,
  backfeed or rail sequencing through this model. The carrier must declare the
  CM5 3.3 V/1.8 V outputs as external supplies where GPIO_VREF needs a source.
- Recorded limits: 5 V input 4.75..5.25 V, absolute -0.5..6.0 V (Table 7);
  GPIO_VREF absolute -0.5..3.6 V; VBAT 2.5..3.5 V. Other per-pin facts are
  trailing comments in the generated sources and `note` fields in the evidence.
- No `internal_pad_groups`: every required ground/power contact needs its own
  carrier connection.

Carrier rules the datasheet states (section, printed page):

- Supply: regulated 5 V, monotonic rise to at least 4.75 V and above it in
  operation. Design the supply for **5 V at up to 2.5 A** (B.3, p35). **5 A at
  5 V is available only by USB-PD negotiation**: `CC1`/`CC2` wired to the
  USB-C power connector let the module's PMIC request it (2.12.1, Table 14). Test target: 2 A load with the rail above 4.75 V, ideally
  4.9 V (5.1).
- Nothing may be powered before 5 V, and no external voltage may sit on any
  pin while CM5 is off, or it may not power up again (3.1, 4.2.1). Sequence:
  5 V, PMIC_Enable, 3.3 V, then 1.8 V at least 1 ms later.
- GPIO_VREF: tie to CM5 3.3 V or 1.8 V, never float or ground. An external
  2.5 V is allowed only while 1.8 V is on and must discharge within 1 ms of
  1.8 V falling (2.9). At most 50 mA total on the 28 GPIOs.
- 3.3 V and 1.8 V outputs: 300 mA per pin, 600 mA per rail. Loads on 1.8 V
  must go to zero on power loss; 3.3 V must never fall below 1.8 V (4.2.1).
- USB 3.0: TX is AC-coupled on the module; no RX capacitor is asked of the
  carrier. Pairs may be P/N swapped; the USB 2.0 pairs may not. 90 ohm,
  0.1 mm in-pair matching. `VBUS_EN` is active high and drives an external
  power switch for both USB 3.0 ports.
- PCIe: TX is AC-coupled on the module; RX needs capacitors (220 nF) at the
  peripheral transmitter, which cards carry themselves. `PCIe_CLK_nREQ` must
  be connected (low requests the clock) or no clock is output. `PCIe_nRST` is
  active low. The clock pair is not capacitively coupled on CM5, unlike CM4.
  `PCIE_PWR_EN` is active high; `PCIE_nWAKE` is unsupported in software.
- `nRPIBOOT` must be low within 2 ms of 5 V rising to boot over USB 2.0
  (`USB_N`/`USB_P`). `EEPROM_nWP` must be low before power-up to protect.
- `PWR_Button` and `PMIC_Enable` are pulled up to **5 V** on the module:
  switch them to ground only; do not drive them from 3.3 V logic outputs.
- `LED_nPWR` must be buffered. `LED_nACT` sinks 20 mA and is 5 V tolerant.
- `Fan_PWM` is open drain and loses its drive when CM5 shuts down; a fan on
  5 V may keep running unless its supply is switched (2.11).
- `WL_nDisable`/`BT_nDisable` may only be pulled low, never driven high.
- HDMI DDC/CEC/HPD have no ESD protection on CM5 (CM4 had it).
- Ethernet pairs 100 ohm, 0.15 mm in pair; LEDs sink 8 mA at 3.3 V.

## Mechanical contract and remaining checks

Verified against CM5 datasheet Fig. 4 (printed dimensions) and Table 13:
55 x 40 mm outline, four M2.5 holes inset 3.5 mm (33 x 48 mm spacing), socket
centrelines 3 mm inside the long edges (34 mm apart), socket centre 21.5 mm
from the antenna-end hole row, pin 1 end away from the antenna, wireless
cutout position. Verified against the official CM5IO revision 2 footprint:
2.7 mm NPTH holes and every one of the 200 land centres at the exported pad-1
poses, rotation and row order.

The CM5 poses are **not** the CM4 poses: CM4IO v5 has the sockets 33.92 mm
apart, CM5 34.0 mm, so each anchor moves 0.04 mm outward. That is inside any
mating tolerance, but the CM5 numbers are the documented ones.

Carried over from the CM4 package on the strength of the datasheet's "mostly
compatible" statement, not from a CM5 drawing: the five front-side body
keepouts (re-centred on the CM5 socket centrelines, courtyard + 0.3 mm), the
3 mm screw-head clearance radius (a carrier choice), and the footprint file.
Fig. 4 is a small raster marked approximate; no CM5 STEP model or dimensioned
underside component map was reviewed, so the keepouts stay conservative: the
whole body footprint except the two socket corridors.

The 1.5 mm stacking option provides **zero spare component height under
CM5**. Tracks under the body are allowed. Back-side components are subject to
enclosure clearance, which is not modeled here.

Height: PCB 1.24 mm +/-10 %, SoC 2.2 +/-0.15 mm including balls, bare module
4.6 mm (the feature list says 4.7 mm), mounted 4.94 mm at 1.5 mm stacking or
7.44 mm at 4.0 mm. The datasheet gives no heatsink dimensions or hole use; it
says CM5 has less passive heat sinking than Raspberry Pi 5, throttles to hold
the SoC below 85 C, and operates from -20 to +85 C. Thermal design, a
heatsink on the M2.5 holes and its height are project work. In this datum the
SoC centre is at (33.025, 33.0125) mm and the U.FL at (19.0, 62.433) mm.

For wireless CM5s the carrier owns an all-layer antenna copper/metal keepout:
no metal or ground plane under the antenna, a ground cutout of at least
6.5 x 11 mm, preferably 8 x 15 mm, 10 mm clearance around the antenna, and the
antenna facing the edge of a plastic enclosure. In this datum the minimum
projection is x=20.5..31.5, y=58.5..65 mm, the same place as on CM4. No RF
performance or enclosure qualification is implied.

`CM5Mounting180` is an exact 180 degree rotation of `CM5Mounting` about
(30 mm, 37.5 mm). It keeps the envelope and hole locations, swaps the socket
sides and puts the antenna at y=10. The consumer must rotate its antenna
exclusion too.

## Evidence and regeneration

- [CM5 datasheet](https://datasheets.raspberrypi.com/cm5/cm5-datasheet.pdf)
  (RP-008180-DS-8, history entry 19 November 2026): printed p15 power
  sequence; p16 Fig. 4; pp17-22 Table 4; p25 Table 7; pp34-35 appendix B.
- [Official CM5IO KiCad reference](https://pip.raspberrypi.com/categories/1098-design-files),
  revision 2: combined module footprint establishes orientation and pad
  anchors; its `ComputeModule5-CM5` symbol agrees with Table 4 on all 200 pins.
- [Amphenol 10164227 drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10164227.pdf),
  revision C: sheet 1 for the 1001 part, sheet 4 for the 1004 part.

Compact verified facts and source hashes: `evidence/pinout.json` and
`evidence/mechanics.json`. Raw downloads remain in ignored `cache/sdr/` and
`cache/cm5/`. Do not redistribute the vendor reference project or execute
anything in it. Use these facts only for designs employing Raspberry Pi
products, subject to the vendor terms; this package grants no Raspberry Pi
branding rights.

```sh
python packages/profiles/raspberry_pi/cm5/generate.py --check
python -m pytest tests/test_cm5.py
```

The deterministic generator renders the two contextual sockets from the
reviewed compact table. These sockets deliberately do not simulate a CM5.
