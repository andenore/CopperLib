# cyusb3014

Import `github.com/andenore/CopperLib/packages/parts/infineon/cyusb3014`.
Exports: `CYUSB3014_BZXC`.

- `CYUSB3014_BZXC`: Infineon (Cypress) EZ-USB FX3 USB 3.0 SuperSpeed peripheral controller, 512 kB SRAM,
  32-bit GPIF II, 0..70 °C, 121-ball FBGA 10 x 10 x 1.2 mm at 0.8 mm pitch. All 121 balls are declared.
  Footprint `footprints/BGA-121_10x10mm_P0.8mm_Infineon.kicad_mod`.

No production qualification is claimed. Pin map, supply limits and the obligations below are source facts;
land pattern, assembly, signal integrity and USB compliance remain open.

## Sources

Download to the ignored repository-root `cache/cyusb3014/`; hashes are in `evidence/contract.json`.

| File | Document | SHA-256 |
| --- | --- | --- |
| `fx3-datasheet.pdf` | [CYUSB301X/CYUSB201X datasheet, 001-52136 Rev. *Z, 2022-09-29](https://www.infineon.com/assets/row/public/documents/30/49/infineon-cyusb301x-cyusb201x-ez-usb-fx3-superspeed-usb-controller-datasheet-en.pdf) | `50e75613444d8f4207a8234cf5f379485d2f0fc57ed4c1a329f74ad41af5ab37` |
| `an70707.pdf` | [AN70707 hardware design guidelines and schematic checklist, 001-70707 Rev. *Q, 2021-10-26](https://www.infineon.com/assets/row/public/documents/30/42/infineon-an70707---ez-usb-fx3-fx3s-sx3-hardware-design-guidelines-and-schematic-checklist-applicationnotes-en.pdf) | `1099769817997cca4e1741cb4bcc4d5d0789b10aa6240d71f20d9f27af7ffa5d` |
| `an76405.pdf` | [AN76405 boot options, 001-76405 Rev. *L, 2021-12-10](https://www.infineon.com/assets/row/public/documents/24/42/infineon-an76405--ez-usb-fx3-fx3s-boot-options-applicationnotes-en.pdf) | `c19134464ab0f04794e1c419a3c729b8695d8039094f64e8e4024d03dc7ea944` |

`evidence/ball-table.json` holds the 121 balls: Table 7 (pp28-31) name, power domain, I/O and GPIF II role,
with the Figure 6 (p27) label beside it. The two agree on every ball except D11.

## Pins

`GPIOn_ROLE` carries the role in the CYUSB3014 32-bit GPIF II column of Table 7.

| Group | Pins | I/O supply |
| --- | --- | --- |
| GPIF II data | `GPIO0_DQ0`..`GPIO15_DQ15` | VIO1 |
| GPIF II clock and control | `GPIO16_PCLK`, `GPIO17_CTL0`..`GPIO29_CTL12`, `INT_N_CTL15` | VIO1 |
| Boot straps | `GPIO30_PMODE0`, `GPIO31_PMODE1`, `GPIO32_PMODE2` | VIO1 |
| GPIF II data | `GPIO33_DQ16`..`GPIO44_DQ27`; `GPIO45` (GPIO only) | VIO2 |
| GPIF II data | `GPIO46_DQ28`..`GPIO49_DQ31` (UART in the 16-bit configurations) | VIO3 |
| I2S | `GPIO50_I2S_CLK`, `GPIO51_I2S_SD`, `GPIO52_I2S_WS` | VIO3 |
| SPI boot / UART | `GPIO53_SPI_SCK`, `GPIO54_SPI_SSN`, `GPIO55_SPI_MISO`, `GPIO56_SPI_MOSI`, `GPIO57_I2S_MCLK` | VIO4 |
| I2C, JTAG | `I2C_GPIO58_SCL`, `I2C_GPIO59_SDA`, `TDI`, `TDO`, `TMS`, `TCK`, `TRST_N` | VIO5 |
| Clock, reset | `FSLC0`..`FSLC2`, `CLKIN`, `CLKIN_32`, `RESET_N` (CVDDQ); `XTALIN`, `XTALOUT` (AVDD) | CVDDQ / AVDD |
| USB | `SSRXM`, `SSRXP`, `SSTXM`, `SSTXP`, `R_USB3` (U3 supplies); `DP`, `DM`, `R_USB2`, `OTG_ID` (VBUS/VBATT) | - |
| Other | `NC_A11` (do not connect), `O60_D11` (unresolved, leave open) | - |

GPIO53..56 are SPI only for boot and in the 16-bit configurations. In the 32-bit configuration Table 7
assigns them UART_RTS/CTS/TX/RX, and SPI is not available while GPIF II runs 32-bit (AN70707 section 6):
boot from SPI, then configure GPIF II.

## Supplies

| Domain | Balls | Operating | Abs. max | Current |
| --- | --- | --- | --- | --- |
| VDD (core) | B10 C3 E9 F11 H1 J11 L5 L7 | 1.15..1.25 V | 1.25 V | ICC core 200 mA max, VDD + AVDD together |
| AVDD (PLL, oscillator, analog) | A7 | 1.15..1.25 V | 1.25 V | in ICC core; noise max 20 mV p-p |
| U3TXVDDQ | B5 | 1.15..1.25 V | 1.25 V | not itemised; inrush up to 800 mA for ~10 µs with U3RXVDDQ |
| U3RXVDDQ | A2 | 1.15..1.25 V | 1.25 V | as above |
| VIO1 (GPIF II) | H11 L9 | 1.7..3.6 V | 3.6 V | depends on I/O use (KBA85505, not read) |
| VIO2 | F1 | 1.7..3.6 V | 3.6 V | as VIO1 |
| VIO3 | E3 | 1.7..3.6 V | 3.6 V | as VIO1 |
| VIO4 (UART/SPI/I2S) | B1 | 1.7..3.6 V | 3.6 V | as VIO1 |
| VIO5 (I2C, JTAG) | C11 | 1.15..3.6 V | 3.6 V | as VIO1 |
| CVDDQ (clock, reset I/O) | B6 | 1.7..3.6 V | not listed | not itemised |
| VBATT | E10 | 3.2..6 V | not listed | ICC USB 60 mA max, VBUS or VBATT |
| VBUS | E11 | 4.0..6 V | 6 V max input (section 3.3) | as VBATT |
| Ground | 14 x VSS, AVSS (B7), U3VSSQ (A1) | 0 V | - | - |

Suspend/standby currents and the ramp and noise limits are in `evidence/contract.json`.
No `current_max` is declared: the datasheet gives totals, not per-ball currents.

## Footprint

Infineon's package is 10.00 x 10.00 mm, 11 x 11 balls at 0.80 mm, 0.30 mm nominal ball, 1.20 mm maximum
height (Figure 30, 001-54471 *F). AN70707 section 11 recommends an 11 mil BGA pad with 11 mil solder mask and
11 mil paste.

The pinned KiCad `Package_BGA` revision (`7ebfa6b`) has two 10 x 10 mm, 11 x 11, 0.8 mm footprints:
`TFBGA-121_10x10mm_Layout11x11_P0.8mm` with 0.40 mm lands and `XBGA-121_10x10mm_Layout11x11_P0.8mm` with
0.32 mm lands. Grid, pitch and body match; neither land matches the 11 mil (0.2794 mm) recommendation, so
the land is authored here: 0.28 mm round copper lands, paste on the land, A1 at the top left. The mask
opening is not encoded and follows the board rule; AN70707's mask-equals-pad value is not qualified with a
fabricator. SHA-256 `aeaafa29f1aeaf0ae25d3fdf83113f551fc33347f9fd50300383d27baee304e5`. No 3D model is bound.

## Carrier obligations

Datasheet = 001-52136 *Z, AN = AN70707 *Q. None of this is machine-enforced.

### Boot: PMODE[2:0] = GPIO32, GPIO31, GPIO30 (VIO1 domain)

| PMODE[2:0] | Boot |
| --- | --- |
| F00 | Sync ADMux (16-bit) |
| F01 | Async ADMux (16-bit) (AN Table 9 only) |
| F11 | USB boot |
| F1F | I2C; USB boot on failure |
| 1FF | I2C only |
| **0F1** | **SPI; USB boot on failure** |

F = floating (unconnected, or an FPGA pin held as input). Other combinations are reserved (AN76405 Table 1).
SPI boot with USB fallback: PMODE2 (GPIO32, L4) low, PMODE1 (GPIO31, H4) floating, PMODE0 (GPIO30, G4) high
to VIO1. The AN recommends 10 k pull-up and pull-down options on all three. After boot they are GPIOs.
The fallback bootloader enumerates on USB 2.0 only and reports a bus-powered device (AN76405 section 8).

SPI flash on GPIO53 SCK, GPIO54 SSN, GPIO55 MISO, GPIO56 MOSI (VIO4, 1.7..3.6 V), mode 0, about 10/20/30 MHz.
No pull-ups on MISO/MOSI; a 2 k pull-down on MISO is recommended. The flash must support read 03h with
3-byte addressing, 05h, 06h, 02h and D8h; hybrid-sector parts need uniform 64 kB sectors (AN 8.4-8.6).

### Clock: FSLC[2:0] (CVDDQ domain)

| FSLC[2] | FSLC[1] | FSLC[0] | Source |
| --- | --- | --- | --- |
| 0 | 0 | 0 | 19.2 MHz crystal on XTALIN/XTALOUT |
| 1 | 0 | 0 | 19.2 MHz clock on CLKIN |
| 1 | 0 | 1 | 26 MHz clock on CLKIN |
| 1 | 1 | 0 | 38.4 MHz clock on CLKIN |
| 1 | 1 | 1 | 52 MHz clock on CLKIN |

Tie each FSLC pin to CVDDQ through a weak pull-up, or to ground. For a 38.4 MHz external clock:
FSLC2 high, FSLC1 high, FSLC0 low; XTALIN and XTALOUT stay unconnected.

- CLKIN is a CVDDQ-domain input: set CVDDQ to the clock's level, 1.8 V or 3.3 V.
- Clock quality (datasheet Table 4): phase noise at most -75 dB at 100 Hz, -104 at 1 kHz, -120 at 10 kHz,
  -128 at 100 kHz and -130 at 1 MHz offset; frequency deviation at most 150 ppm; duty cycle 30..70 %;
  overshoot at most 3 %, undershoot at most -3 %; rise/fall at most 3 ns. The sources give no jitter figure
  beyond this phase-noise mask.
- XTALIN/CLKIN must be stable before leaving standby or suspend (Figure 29).
- Crystal option only: 19.2 MHz ±100 ppm, within 2 cm, no vias, no series resistor, load capacitors from the
  crystal's CL (AN 5.1). XTALIN/XTALOUT are 1.2 V (AVDD) pins.

### USB SuperSpeed and Hi-Speed

- `R_USB3` (B3): 200 Ω ±1 % to ground. `R_USB2` (C8): 6.04 kΩ ±1 % to ground.
- 0.1 µF AC-coupling capacitors on SSTXP and SSTXM, placed symmetrically. With a connector they go near
  the connector; with a hub or embedded controller on the same PCB they go near the FX3 TX pins (AN 12.1 and
  appendix B). The AN puts no capacitor on the FX3 SSRX pins: the capacitors on that pair belong to the
  other transmitter and are that design's obligation.
- Cut out the ground plane directly under the AC capacitors in the shape of the capacitors (AN Figures 16, 17).
- FX3 SSTX goes to the hub or controller RX, FX3 SSRX to its TX. The SS pair polarity may be swapped; the PHY
  detects it.
- 90 Ω differential ±7 %, under 3 inches, solid ground reference without splits, no stubs, no vias on SS where
  avoidable (ground vias about 40 mil from signal vias otherwise), no 90° bends; SS pairs matched within
  0.12 mm, DP/DM within 1.25 mm.
- SS pins have only ±2.2 kV HBM protection. External ESD parts on SS must add at most 0.5 pF. Whether an
  on-board link needs them is a consumer decision.
- `OTG_ID` may stay unconnected for a device-only design; ground it for dual role.

### VBUS and VBATT

The USB I/O runs from an internal 3.3 V regulator fed by VBUS or VBATT; one or both must be present when USB
is used. With both in range VBUS is the primary supply unless firmware overrides it.

- VBUS is also the attach indication. Below 4.1 V the FX3 behaves as if no VBUS is connected: it does not
  enumerate, and if VBUS falls during operation the firmware turns the PHY off and disconnects (AN section 4).
- VBUS must never exceed 6 V; a connector that can see a charger needs an overvoltage protector (the AN names
  NCP360). AN Table 3 puts 0.1 µF on VBUS; the schematic checklist asks for 1 µF and for overvoltage protection.
- Bus-powered: VBUS from the connector feeds the pin and the board regulators.
- Self-powered: VBUS carries only the attach indication and the USB I/O supply; the board rails come from
  elsewhere. VBATT may take a stable 3.2..6 V rail.
- Self-powered and permanently wired to a host port on the same PCB: the VBUS pin must still see 4.1..6 V
  (5 V typical) whenever the device is to be attached; the sources make no exception for a fixed link.
  A lower in-system rail on VBUS (the AN's example is a switched 3.3 V) works only with VBATT supplied and
  the firmware override that makes VBATT the primary supply. Inference, not a source statement: feeding the
  pin from the host port's switched 5 V lets the firmware see the host port's power state, which an
  always-on 5 V rail hides.
- Erratum 2: in USB boot (which includes the USB fallback of SPI boot) the bootloader does not check VBUS. A
  self-powered FX3 that starts before the host is connected enters low-power mode and does not wake on
  connection. Workaround: reset the FX3 after the host is up, so give the host control of RESET#.

### Decoupling (AN Table 3, Figure 1), ceramic, at the balls

| Domain (balls) | Per ball | Per group |
| --- | --- | --- |
| VDD (B10, J11) | 0.01 µF and 0.1 µF | 22 µF for all VDD |
| VDD (H1, L7, F11, L5) | 0.1 µF | |
| VDD (C3, E9) | 0.01 µF | |
| AVDD (A7) | 0.1 µF | 2.2 µF, behind a ferrite bead |
| U3RXVDDQ (A2) | 0.1 µF | 22 µF, behind a ferrite bead |
| U3TXVDDQ (B5) | 0.1 µF | 22 µF, behind a ferrite bead |
| CVDDQ (B6) | 0.01 µF and 0.1 µF | ferrite bead when shared with a VIO rail |
| VIO1 (L9, H11) | 0.1 µF | 0.01 µF |
| VIO2 (F1), VIO3 (E3), VIO4 (B1), VIO5 (C11) | 0.01 µF and 0.1 µF each | |
| VBUS (E11) | 0.1 µF | |

- The datasheet requires the 22 µF on each of U3TXVDDQ and U3RXVDDQ (Table 8 notes).
- VDD, AVDD, U3TXVDDQ and U3RXVDDQ come from the same 1.2 V supply (datasheet section 11); AVDD, U3TXVDDQ,
  U3RXVDDQ and CVDDQ are each isolated with a ferrite bead (AN Figure 1 uses MPZ2012S601A; checklist item 3).
  No choke on VDD itself.
- The U3 supplies draw up to 800 mA for about 10 µs when the SuperSpeed PHY starts. VDD must not fall
  below 0.83 V for more than 200 ns or the internal POR resets the chip (AN 4.2).
- Noise: at most 100 mV p-p on every supply, 20 mV p-p on AVDD (datasheet Table 8); the AN asks for less
  than 70 mV ripple on the AVDD, CVDDQ and U3 sources.
- Power traces 25 mil, vias at least 30 mil pad / 15 mil hole (AN 12.1).

### Power sequencing and RESET#

- No power-up sequence is required between domains. Ramp 0.2..50 V/ms, monotonic.
- Hold RESET# low for at least 1 ms with the supplies stable (tRPW 1 ms; power-on reset time 1 ms). Keep RESET# high at least 5 ms between resets (tRH). The bootloader starts 1 ms after release
  with a clock input, 5 ms with a crystal (tRR).
- RESET# is a CVDDQ-domain input. An RC reset needs its capacitor at the pin and must meet the 1 ms.
- All I/Os are tristated during hard reset; afterwards the bootloader drives the pins of the selected boot mode.
- VIO1 must stay on in normal, suspend and standby modes (erratum 1). VIO2..VIO5 may be turned off only while
  their interface is unused.

### GPIF II

- At most 100 MHz, at most 16 pF load per pin. `GPIO16_PCLK` is the clock of every synchronous interface.
- 22 Ω series resistors on the GPIF lines; length-match the bus within 500 mil; simulate with the IBIS model
  beyond 5 inches (AN section 6).
- `INT_N_CTL15` cannot be a GPIO: leave it floating or pull it up to VIO1 when unused.

### JTAG, I2C, 32 kHz, unused pins

- JTAG (VIO5): no external pull resistors. TDI, TMS and TRST# have fixed 50 k pull-ups, TCK a fixed 10 k
  pull-down. Debug only, no boundary scan.
- I2C (VIO5): master only; 2 k pull-ups to VIO5 when an EEPROM is fitted. At VIO5 = 1.2 V only 100 kHz.
- `CLKIN_32`: optional 32.768 kHz watchdog clock, duty 40..60 %, ±200 ppm, rise/fall at most 200 ns; may stay
  unconnected.
- Unused I/Os: leave open and enable the internal pull-ups in firmware. Unused outputs float.
  `XTALIN`, `XTALOUT`, `CLKIN`, `CLKIN_32` may stay unconnected when unused.
- `NC_A11`: no connect.

## Unresolved

- D11: Table 7 prints `O[60]` (VIO5, output, "GPIO"), Figure 6 prints NC. The ball is an unmodeled optional
  pad that cannot be put on a net; leave it open.
- Table 7 prints nine supply rows and one NC row without a ball number; Figure 6 accounts for all 121 balls.
- `vih` is not declared: it is 0.625 x VCC for 2.0..3.6 V and VCC - 0.4 V for 1.7..2.0 V. Thresholds for VIO5
  below 1.7 V are not in the datasheet. Check logic-high margins by hand.
- Absolute maximum of CVDDQ, VBATT and VBUS is not in section 17.1.
- The drive mode of `I2C_GPIO58_SCL`/`I2C_GPIO59_SDA` is not stated; none is declared.
- Solder-mask opening, paste and assembly of the 0.28 mm land are not qualified.
- Per-domain VIO current, the IBIS model and the Infineon kit schematics were not read. The Nuand bladeRF
  design was not consulted: nothing here is taken from it.
