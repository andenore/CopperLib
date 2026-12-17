# m2-key-m-2199230

Import `github.com/andenore/CopperLib/packages/parts/te/m2-key-m-2199230`.
Exports: `TE_1_2199230_4`.

- `TE_1_2199230_4`: TE Connectivity M.2 (NGFF) Socket 3 connector, Key M,
  0.5 mm pitch, 4.2 mm maximum height (4.1 mm nominal), 10 u-inch gold.
  Rated 50 VAC and 0.5 A per contact, -40 to +85 C. TE lists it as ACTIVE.
  Sources:
  - Footprint: [TE application specification 114-115006 Rev C](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocNm=114-115006&DocType=Specification%20Or%20Standard&DocLang=English&DocFormat=pdf&PartCntxt=1-2199230-4),
    Figure 2, the recommended PCB layout for the 2.25H/3.2H/4.2H sockets.
  - Height: TE quick reference guide 1-1773702-1.
  - Pin names: the Key M table of a host vendor,
    [Radxa ROCK 5B v1.45 schematic](https://dl.radxa.com/rock5/5b/docs/hw/radxa_rock_5b_v1450_schematic.pdf),
    checked against Figure 6 of the
    [Raspberry Pi CM5 IO Board data sheet](https://datasheets.raspberrypi.com/cm5/cm5io-datasheet.pdf).

## Pins

The names are the PCI-SIG Socket 3 Key M names, with `#` changed to `_N`, `/`
changed to `_`, and `3.3V` changed to `P3V3_<n>`. Positions 59 to 66 are the
key and have no contact.

| Function | Pins |
|---|---|
| GND | 1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75 |
| 3.3V | 2, 4, 12, 14, 16, 18, 70, 72, 74 |
| Lane 3 | 5 PERn3, 7 PERp3, 11 PETn3, 13 PETp3 |
| Lane 2 | 17 PERn2, 19 PERp2, 23 PETn2, 25 PETp2 |
| Lane 1 | 29 PERn1, 31 PERp1, 35 PETn1, 37 PETp1 |
| Lane 0 | 41 PERn0/SATA-B+, 43 PERp0/SATA-B-, 47 PETn0/SATA-A-, 49 PETp0/SATA-A+ |
| Clock | 53 REFCLKn, 55 REFCLKp |
| Sideband | 10 DAS/DSS#/LED1#, 38 DEVSLP, 50 PERST#, 52 CLKREQ#, 54 PEWAKE#, 68 SUSCLK, 69 PEDET |
| N/C | 6, 8, 20, 22, 24, 26, 28, 30, 32, 34, 36, 40, 42, 44, 46, 48, 56, 58, 67 |
| Solder pegs | MP (two lands) |

The spec names lanes from the host's side:

- PET is host transmit. The CM5 IO Board wires CM5 PCIe TX to pins 47/49.
- PER is host receive. The CM5 IO Board wires CM5 PCIe RX to pins 41/43.

`footprints/TE_2199230_M2_KeyM_4.2H.kicad_mod` is authored from Figure 2. The
origin is on the line through the two locating holes.

- Odd contacts 1 to 75 sit at y = -1.55 mm and even contacts 2 to 74 at
  y = +1.09 mm. The 1.14 mm gap between the rows matches Figure 2's reference
  dimension.
- Each land is 0.30 x 1.50 mm, at x = -9.25 + (n - 1) x 0.25 mm.
- The Key M positions 59 to 66 have no land.
- There are two NPTH locating holes: 1.1 mm at x = -11 on the pin-1 side and
  1.6 mm at x = +11.
- There are two 1.2 x 2.75 mm solder-peg lands at (+/-11.385, +4.97).

## Board obligations

- Feed 3.3 V to all nine 3.3V pins. An NVMe SSD can draw about 2.5 A peaks;
  0.5 A per contact x 9 covers it. Ground all fourteen GND pins.
- Route PET/PER/REFCLK as 85 ohm differential pairs. Put 220 nF AC-coupling
  capacitors on PET (host transmit). The card has its own on PER.
- PCIe tolerates polarity inversion within a pair. The CM5 IO Board swaps
  P/N on lane 0, so a carrier may do the same if it eases routing.
- PERST# is driven by the host (3.3 V). CLKREQ# and PEWAKE# are open drain
  from the card and need host pull-ups to 3.3 V. Leave SUSCLK, DEVSLP and
  DAS/DSS# open if they are unused.
- PEDET: a PCIe card leaves it open and a SATA card grounds it. A PCIe-only host
  may leave it unconnected.
- Solder both MP pegs. Grounding them is a library suggestion.
- Fit the card standoff (see open points) and keep the area under the card free
  of tall parts. The card underside sits 2.48 mm above the PCB (TE QRG).

## Open points

- Standoff positions for 2230/2242/2280 cards are not in any source this
  package may use. They are in the PCI-SIG M.2 specification, which is
  members-only; TE publishes no customer drawing for 1-2199230-4; and the
  Raspberry Pi M.2 HAT+ brief gives only approximate outlines. Confirm them
  against the PCI-SIG spec or a TE/standoff vendor drawing before layout.
- Figure 2's dimensions were read from an 833 px raster image. One 21 +/-0.05 mm
  dimension in it could not be tied to a feature.
- Omitting the Key M lands (59 to 66) is an inference. Figure 2 is the generic
  layout for all keys.
- Pins 40/42/44 (SMB_CLK, SMB_DATA, ALERT#) and 56/58 (MFG_DATA, MFG_CLOCK) use
  their names from later spec revisions. The host tables used show them N/C, so
  that naming is unverified; they are modelled as N/C.
- No 3D model is bound; the generated body uses the 4.2 mm height.

Compact facts and the source hashes are in `evidence/source.json`. te.com
refuses scripted downloads, so its documents were read and hashed in a browser.
The host schematics are in the ignored `cache/sdr-power/`.
