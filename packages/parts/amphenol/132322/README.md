# 132322

Import `github.com/andenore/CopperLib/packages/parts/amphenol/132322`.
Exports: `AMPHENOL_132322`.

- `AMPHENOL_132322`: Amphenol RF SMA end-launch PCB jack, 50 ohm, 0.250 in
  square flange, for 1.57 mm (0.062 in) boards. Source: [customer drawing
  132322 rev D, 2011-11-30](https://www.amphenolrf.com/en-us/assets/file/4065786498/),
  recommended PCB layout and notes: DC-18 GHz, VSWR 1.3 max, 1500 Vrms,
  500 mating cycles. Amphenol RF lists it as Active, with stock at Mouser,
  DigiKey and Farnell (2026-12-03).
- Pins: `SIGNAL` (1, centre contact) and `GND` (2, body lands).

It replaces the Samtec SMA-J-P-H-ST-EM1 first considered: samtec.com says
that part "is only available to existing customers" and shows no distributor
stock. The existing `packages/parts/molex/73251-2200` is a right-angle
through-hole jack, not an edge launch.

## Launch geometry (drawing 132322 rev D)

- Board thickness 1.57 mm. Nothing else about the stackup is stated: no
  dielectric, copper weight, trace width, ground clearance or via pattern.
  Amphenol RF offers an HFSS 3D component model (account required) for
  launch design.
- Top side: three 1.50 mm wide lands at 2.77 mm pitch. The centre land is
  4.25 mm long; the two ground lands are 3.95 mm long, start 0.30 mm further
  from the edge and end level with it.
- Bottom side: two 1.50 x 3.95 mm ground lands, 5.54 mm apart.
- The distance from the board edge to the centre land is not dimensioned (the
  drawing, marked do-not-scale, suggests about 0.4 mm). The footprint puts the
  centre land's outer end on the edge; its origin is there, the board lies at
  +y and the jack body overhangs at -y.

`footprints/Amphenol_132322_SMA_EndLaunch.kicad_mod` carries the three top
lands and the two bottom 1.50 x 3.95 mm ground lands (`B.Cu` and `B.Mask`, no
paste). It needs a CopperScript that imports lands on the side opposite the
part; older versions refuse the footprint.

## Board obligations

- Put the jack on the board edge with the edge line at the footprint origin.
- Stitch the two bottom ground lands to the top ground lands and the ground
  planes with vias close to the lands. Have the bottom legs soldered too: the
  footprint has no paste there, so tell the assembler or do it by hand.
- Design the launch for the board's stackup: the 1.5 mm centre land is much
  wider than a 50 ohm line on a thin prepreg, so clear the inner ground under
  it as needed and verify the transition (simulation or TDR) to 6 GHz.
- Keep ground stitching vias along the 50 ohm line from the launch.

Compact facts and the source hash are in `evidence/source.json`. The drawing
could not be cached: amphenolrf.com refuses non-browser downloads, so it was
read and hashed in the built-in browser.
