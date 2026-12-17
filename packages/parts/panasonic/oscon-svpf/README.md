# oscon-svpf

Import `github.com/andenore/CopperLib/packages/parts/panasonic/oscon-svpf`.
Exports: `OSCON_16SVPF560MX`.

- `OSCON_16SVPF560MX`: Panasonic OS-CON SVPF conductive-polymer aluminium solid
  capacitor, SMD vertical can.
  - 560 uF +/-20 %, 16 V.
  - ESR 18 mOhm max at 100 to 300 kHz.
  - Ripple 3.9 A rms at 100 kHz and 105 C.
  - -55 to +105 C, 5000 h endurance at 105 C.
  - Size code E10: 8.0 mm can, 10.0 mm long, 8.3 x 8.3 mm seat plate.
  Source: [SVPF series data sheet AAB8000C177](https://industrial.panasonic.com/cdbs/www-data/pdf/AAB8000/AAB8000C177.pdf),
  page 1 (specifications, dimensions) and page 2 (characteristics list).
  Land pattern: [AAB8000COL10, 31-Oct-25](https://industrial.panasonic.com/cdbs/www-data/pdf/AAB8000/AAB8000COL10.pdf),
  size code E10.

Why 560 uF rather than 470 uF: Silvertel asks for at least 470 uF, 16 V across
the Ag5405 output. Panasonic lists no 470 uF OS-CON rated 10 V or more in a
10 mm-class can. Its 470 uF 16 V part, 16SVPE470M, is 10 x 12.6 mm, and the 6.3 V
470 uF parts are under-rated. The 16SVPT560MX and 16SVT560MX have the same rating
and size and could be second sources.

Height: Panasonic's model page lists 10 mm maximum. The data sheet gives E10 as
10.0 mm with a +/-0.5 mm tolerance, so the part records 10.5 mm. Treat 10.5 mm
as the keep-out height.

`footprints/Panasonic_OSCON_E10.kicad_mod` is authored from AAB8000COL10:
- Pads are 4.15 x 1.9 mm, with a 2.8 mm gap and 11.1 mm overall.
- Pad 1 (`PLUS`) is on the chamfered seat-plate side; the can is marked on the
  negative side.

## Board obligations

- At the Ag5405 output (VDC_P to VDC_N), place it directly at the module pins.
  At 5 V it runs at 31 % of rating.
- Leakage can reach 1.8 mA. Allow for it in any hold-up or discharge timing.
- Ripple current is 3.9 A rms at 100 kHz. Check the actual ripple against the
  frequency correction factors on page 2 if the cap sits after a switching stage.
- Reflow: peak 250 C, at most 2 cycles for SVPF (AAB8000COL10, condition C).

## Open points

- Distributor stock and lifecycle beyond Panasonic's own model pages were not
  checked.
- The PDFs could not be saved locally: Panasonic refuses scripted downloads.
  They were read and hashed in a browser (see `evidence/source.json`).

Compact facts and the source hashes are in `evidence/source.json`.
