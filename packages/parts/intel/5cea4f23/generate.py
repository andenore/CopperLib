"""Deterministically render the Cyclone V E 5CEA4 F23 part and its land pattern.

Default run: read evidence/pinout.json and write part.copper and the footprint.
`--check` fails on stale outputs and never writes. Neither mode downloads or
reads the vendor files.

`--derive DIR` is the reviewed one-off step that rebuilds evidence/pinout.json
from the official Altera pin-out text files kept in the ignored cache
(cache/5cea4/src: 5ceba4.txt plus 5cefa4/5ceba2/5ceba5/5ceba7/5ceba9.txt for
the variant and migration comparison). The files are parsed as tab-separated
text only; nothing in them is executed.
"""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parent
PINOUT = ROOT / "evidence/pinout.json"
PART = ROOT / "part.copper"
FOOTPRINT = "footprints/Altera_FBGA-484_23x23mm_P1.0mm_NSMD0.38.kicad_mod"
ROWS = ["A", "B", "C", "D", "E", "F", "G", "H", "J", "K", "L", "M", "N", "P", "R", "T", "U", "V", "W", "Y", "AA", "AB"]
BALLS = [f"{row}{col}" for row in ROWS for col in range(1, 23)]
BANKS = ["2A", "3A", "3B", "4A", "5A", "5B", "7A", "8A"]
PITCH, BODY, LAND = 1.0, 23.0, 0.38

# Recommended operating conditions, CV-51002 2023.05.23 Table 4 (pp. 8-9).
# VCCIO/VCCPD/VCCPGM limits span the lowest and highest selectable nominal.
LIMITS = {
    "VCC": ("1.07", "1.13"), "VCC_AUX": ("2.375", "2.625"), "VCCA_FPLL": ("2.375", "2.625"),
    "VCCIO": ("1.14", "3.465"), "VCCPD": ("2.375", "3.465"), "VCCPGM": ("1.71", "3.465"),
    "VCCBAT": ("1.2", "3.0"),
}
# Dedicated configuration/JTAG pins: (domains, directions, connection). Connection
# follows PCG-01014-3.2 pp. 3-7: pins that must be strapped, pulled or driven are
# required; pins Altera says to leave unconnected when unused are optional.
DEDICATED = {
    "MSEL0": ("digital", "input", "required"), "MSEL1": ("digital", "input", "required"),
    "MSEL2": ("digital", "input", "required"), "MSEL3": ("digital", "input", "required"),
    "MSEL4": ("digital", "input", "required"), "nCE": ("digital", "input", "required"),
    "nCONFIG": ("digital", "input", "required"), "nSTATUS": ("digital", "bidirectional", "required"),
    "CONF_DONE": ("digital", "bidirectional", "required"), "DCLK": ("clock,digital", "bidirectional", "required"),
    "AS_DATA0": ("digital", "bidirectional", "optional"), "AS_DATA1": ("digital", "bidirectional", "optional"),
    "AS_DATA2": ("digital", "bidirectional", "optional"), "AS_DATA3": ("digital", "bidirectional", "optional"),
    "nCSO": ("digital", "bidirectional", "optional"), "TCK": ("clock,digital", "input", "required"),
    "TMS": ("digital", "input", "required"), "TDI": ("digital", "input", "required"),
    "TDO": ("digital", "output", "optional"),
}


def ball_key(ball):
    match = re.fullmatch(r"([A-Z]+)(\d+)", ball)
    return ROWS.index(match[1]), int(match[2])


def pin_name(pin):
    """CopperScript pin identifier for one pinout.json row."""
    function, ball = pin["function"], pin["ball"]
    if function == "IO":
        return f"IO_{pin['bank']}_{ball}"
    if function in DEDICATED or function == "VCCBAT" or function.startswith("VREFB"):
        return function
    if function == "RREF_TL":
        return "RREF"
    return f"{function}_{ball}"


def pin_comment(pin):
    notes = []
    if "lvds" in pin:
        lvds = pin["lvds"]
        channel = f"{lvds['channel']}{lvds['polarity']}"
        notes.append(f"DIFFIO_{lvds['kind'].upper()}_{channel} / DIFFOUT_{channel}")
    for key in ("clock", "rzq"):
        if key in pin:
            notes.append(pin[key])
    notes.extend(pin.get("pll", []))
    if pin.get("config") and pin["config"] != pin["function"]:
        notes.append(f"config {pin['config']}")
    if "alias" in pin:
        notes.append(f"also {pin['alias']}")
    for key, label in (("dqs_x8", "x8"), ("dqs_x16", "x16")):
        if key in pin:
            notes.append(f"{label} {pin[key]}")
    if pin["function"] != "IO" and pin.get("bank"):
        notes.append(f"bank {pin['bank']}")
    return "; ".join(notes)


def pin_line(pin):
    function, name = pin["function"], pin_name(pin)
    extra = ""
    if function == "IO":
        domains = "clock,digital" if "clock" in pin else "digital"
        directions, connection = "bidirectional", "optional"
    elif function in DEDICATED:
        domains, directions, connection = DEDICATED[function]
    elif function == "GND":
        domains, directions, connection = "ground", "passive", "required"
    elif function in ("DNU", "NC"):
        domains, directions, connection = "", "", "do_not_connect"
    elif function.startswith("VREFB"):
        domains, directions, connection = "analog", "input", "required"
    elif function == "RREF_TL":
        domains, directions, connection = "analog", "passive", "required"
    else:
        family = next(key for key in sorted(LIMITS, key=len, reverse=True) if function.startswith(key))
        low, high = LIMITS[family]
        domains, directions, connection = "power", "input", "required"
        extra = f" voltage_min = {low} V; voltage_max = {high} V;"
    fields = f'number = "{pin["ball"]}";'
    if domains:
        fields += f' domains = "{domains}"; directions = "{directions}";'
    line = f"    pin {name} {{ {fields} connection = {connection};{extra} }}"
    comment = pin_comment(pin)
    return f"{line} // {comment}" if comment else line


def render_part(data):
    pins = data["pins"]
    if sorted((pin["ball"] for pin in pins), key=ball_key) != BALLS:
        raise ValueError("pin table must hold every ball A1..AB22 exactly once")
    names = [pin_name(pin) for pin in pins]
    if len(set(names)) != len(names):
        raise ValueError("pin names are not unique")
    source = data["source"]

    def lvds_order(pin):
        lvds = pin.get("lvds")
        return (int(lvds["channel"][1:]), "pn".index(lvds["polarity"])) if lvds else (999, 0)

    def section(title, rows):
        return [f"    // {title}", *map(pin_line, rows)] if rows else []

    by = lambda test: [pin for pin in pins if test(pin)]
    lines = [
        "// Generated from evidence/pinout.json by generate.py; do not edit by hand.",
        "// Altera (Intel) Cyclone V E 5CEA4 in F23: 484-ball FineLine BGA, 23 x 23 mm, 1.0 mm pitch,",
        "// wire bond. Ordering codes 5CEBA4F23* (pin-out PT-5CEBA4) and 5CEFA4F23* (PT-5CEFA4 lists the",
        "// same F484 ball functions). User I/O is IO_<bank>_<ball>; the trailing comment on each pin gives",
        "// the true LVDS channel / emulated LVDS output channel, clock-input, PLL, OCT, configuration and",
        "// DQS group functions from the pin-out file. Carrier obligations are in README.md.",
        "part CYCLONE_5CEA4F23 {",
        '    category = "fpga";',
        '    manufacturer = "Altera";',
        f'    footprint = "{FOOTPRINT}";',
        "    // Same 23 x 23 mm, 22 x 22 ball, 1.0 mm outline.",
        '    model = "github.com/KiCad/kicad-packages3D/Package_BGA.3dshapes/BGA-484_23.0x23.0mm_Layout22x22_P1.0mm.step";',
        "    height = 2.0 mm;",
        f'    source_document = "{source["title"]}";',
        f'    source_revision = "{source["version"]}";',
        '    source_location = "F484 section; supply limits CV-51002 Table 4; connection policy PCG-01014-3.2";',
        f'    source_url = "{source["url"]}";',
        f'    source_checksum = "sha256:{source["sha256"]}";',
    ]
    for bank in BANKS:
        rows = sorted(by(lambda pin: pin["function"] == "IO" and pin["bank"] == bank), key=lvds_order)
        lines += section(f"Bank {bank}: {len(rows)} user I/O, each line is one half of a true LVDS channel", rows)
    order = list(DEDICATED)
    lines += section("Dedicated configuration pins (bank 9A, VCCPGM)",
                     sorted(by(lambda pin: pin["function"] in DEDICATED and pin["bank"] == "9A"),
                            key=lambda pin: order.index(pin["function"])))
    lines += section("Dedicated configuration and JTAG pins (bank 3A; configuration inputs VCCPGM, JTAG VCCPD3A)",
                     sorted(by(lambda pin: pin["function"] in DEDICATED and pin["bank"] == "3A"),
                            key=lambda pin: order.index(pin["function"])))
    lines += section("Bank reference inputs and PLL reference resistor",
                     sorted(by(lambda pin: pin["function"].startswith("VREFB") or pin["function"] == "RREF_TL"),
                            key=lambda pin: pin["function"].replace("RREF", "~")))
    groups = sorted({pin["function"] for pin in pins if pin["function"].startswith("VCC")},
                    key=lambda name: (["VCC", "VCCIO", "VCCPD", "VCCPGM", "VCCA_FPLL", "VCC_AUX", "VCCBAT"].index(
                        re.match(r"VCCIO|VCCPD|VCCPGM|VCCA_FPLL|VCC_AUX|VCCBAT|VCC", name)[0]), name))
    for group in groups:
        rows = sorted(by(lambda pin: pin["function"] == group), key=lambda pin: ball_key(pin["ball"]))
        lines += section(f"{group}: {len(rows)} ball{'s' * (len(rows) > 1)}", rows)
    for group, title in (("GND", "Ground"), ("DNU", "Do not use: leave floating"),
                         ("NC", "No connect in A2/A4; bank 7A I/O or DNU in larger F23 densities (README)")):
        rows = sorted(by(lambda pin: pin["function"] == group), key=lambda pin: ball_key(pin["ball"]))
        lines += section(f"{title}: {len(rows)} balls", rows)
    if len(lines) - 17 - sum(line.startswith("    //") for line in lines) != 484:
        raise ValueError("a pin was not rendered")
    return "\n".join([*lines, "}", ""])


def render_footprint():
    half, origin = BODY / 2, -(len(ROWS) - 1) * PITCH / 2
    name = Path(FOOTPRINT).stem
    lines = [
        f'(footprint "{name}" (version 20240108) (generator "CopperLib 5cea4f23 generate.py") (layer "F.Cu")',
        ' (descr "Altera 484-pin FineLine BGA wire bond, 23x23 mm body, 22x22 balls at 1.0 mm (04R-00434 / JEDEC MS-034 AAJ-1); '
        '0.38 mm NSMD lands per AN 114 Table 3 (1.00 mm wirebond); mask/paste and assembly qualification pending")',
        ' (attr smd)',
        f' (fp_rect (start {-half:g} {-half:g}) (end {half:g} {half:g}) (stroke (width 0.1) (type default)) (layer "F.Fab"))',
        f' (fp_rect (start {-half - 1:g} {-half - 1:g}) (end {half + 1:g} {half + 1:g}) (stroke (width 0.05) (type default)) (layer "F.CrtYd"))',
        f' (fp_circle (center {-half - 0.4:g} {-half - 0.4:g}) (end {-half - 0.15:g} {-half - 0.4:g}) (stroke (width 0.12) (type default)) (fill none) (layer "F.SilkS"))',
    ]
    for row_index, row in enumerate(ROWS):
        for col in range(1, 23):
            x, y = origin + (col - 1) * PITCH, origin + row_index * PITCH
            lines.append(f' (pad "{row}{col}" smd circle (at {x:.3f} {y:.3f}) (size {LAND} {LAND}) (layers "F.Cu" "F.Paste" "F.Mask"))')
    return "\n".join([*lines, ")", ""])


# --- one-off derivation from the cached vendor pin-out text ------------------

def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _section(path, package="F484"):
    """Rows of the first `package` table of an Altera pin-out .txt, plus its title lines."""
    lines = path.read_text(encoding="cp1252").split("\n")
    start = next(i for i, line in enumerate(lines)
                 if line.startswith("Bank Number") and line.split("\t")[7].strip() == package)
    rows = []
    for line in lines[start + 1:]:
        if line.startswith("Note"):
            break
        cells = [cell.strip().strip('"').strip() for cell in line.split("\t")]
        if len(cells) > 7 and cells[7]:
            rows.append(cells + [""] * 3)
    title = " ".join(" ".join(lines[max(0, start - 5):start]).replace('"', " ").split())
    return rows, re.search(r"Version\s+([\d.]+)", title)[1]


def derive(directory):
    main = directory / "5ceba4.txt"
    rows, version = _section(main)
    pins = []
    for bank, vref, function, optional, config, channel, emulated, ball, dqs8, dqs16, *_ in rows:
        pin = {"ball": ball}
        if bank:
            pin["bank"] = bank
        names = function.split(",")
        pin["function"] = names[0]
        if len(names) > 1:
            pin["alias"] = ",".join(names[1:])
        if function == "IO" and vref != f"VREFB{bank}N0":
            raise ValueError(f"{ball}: unexpected VREF group {vref}")
        if config:
            pin["config"] = config
        if channel:
            match = re.fullmatch(r"DIFFIO_(TX|RX)_([LRTB]\d+)([pn])", channel)
            if emulated != f"DIFFOUT_{match[2]}{match[3]}":
                raise ValueError(f"{ball}: emulated channel {emulated} does not follow {channel}")
            pin["lvds"] = {"kind": match[1].lower(), "channel": match[2], "polarity": match[3]}
        for item in filter(None, optional.split(",")):
            if item.startswith("CLK"):
                pin["clock"] = item
            elif item.startswith("RZQ"):
                pin["rzq"] = item
            elif item.startswith("FPLL"):
                pin.setdefault("pll", []).append(item)
            else:
                raise ValueError(f"{ball}: unknown optional function {item}")
        if dqs8:
            pin["dqs_x8"] = dqs8
        if dqs16:
            pin["dqs_x16"] = dqs16
        pins.append(pin)
    pins.sort(key=lambda pin: ball_key(pin["ball"]))
    base = {row[7]: row for row in rows}
    raw_counts = Counter(row[2] for row in rows)
    totals = {
        "balls": len(rows),
        "user_io": raw_counts["IO"],
        "io_per_bank": {bank: sum(row[0] == bank and row[2] == "IO" for row in rows) for bank in BANKS},
        "functions": {name: raw_counts[name] for name in sorted(raw_counts) if name != "IO"},
    }
    comparison = {}
    for label, filename in (("5CEFA4", "5cefa4.txt"), ("5CEBA2", "5ceba2.txt"), ("5CEBA5", "5ceba5.txt"),
                            ("5CEBA7", "5ceba7.txt"), ("5CEBA9", "5ceba9.txt")):
        path = directory / filename
        other_rows, other_version = _section(path)
        other = {row[7]: row for row in other_rows}
        changes = {}
        for ball in BALLS:
            old, new = base[ball], other[ball]
            if (old[0], old[2]) != (new[0], new[2]):
                key = f"{old[0]} {old[2]} -> {new[0]} {new[2]}".replace("  ", " ").strip()
                changes.setdefault(" ".join(key.split()), []).append(ball)
        same = [ball for ball in BALLS if (base[ball][0], base[ball][2]) == (other[ball][0], other[ball][2])]
        comparison[label] = {
            "file": filename, "version": other_version, "sha256": _sha(path),
            "user_io": sum(row[2] == "IO" for row in other_rows),
            "function_changes": changes,
            "same_function_other_optional": sorted((b for b in same if base[b][3] != other[b][3]), key=ball_key),
            "same_function_other_config": sorted((b for b in same if base[b][4] != other[b][4]), key=ball_key),
            "same_function_other_lvds_channel": len([b for b in same if base[b][5:7] != other[b][5:7]]),
        }
    data = {
        "schema": "copperlib-5cea4f23-pinout/v1",
        "source": {
            "title": "Pin Information for the Cyclone V 5CEBA4 Device", "document": "PT-5CEBA4", "version": version,
            "file": "5ceba4.txt", "section": "F484",
            "url": "https://docs.altera.com/v/u/resources/655837/pin-information-for-the-cyclone-v-5ceba4-device-txt-format",
            "sha256": _sha(main),
        },
        "notes": [
            "One row per F484 ball. function is the Pin Name/Function column; alias is its second name.",
            "lvds is the Dedicated Tx/Rx Channel column (DIFFIO_<KIND>_<channel><polarity>); the Emulated LVDS "
            "Output Channel column is always DIFFOUT_<channel><polarity> and is not stored.",
            "clock, pll and rzq split the Optional Function(s) column; config is the Configuration Function column.",
            "Every IO row's VREF column is VREFB<bank>N0 and is not stored.",
        ],
        "source_totals": totals,
        "handbook_cross_check": {
            "document": "Cyclone V Device Handbook Volume 1 (CV-5V2 2023.10.18)",
            "io_per_bank": {"locator": "Table 5-14, A4 F484", "2A": 16, "3A": 16, "3B": 32, "4A": 48,
                            "5A": 16, "5B": 16, "7A": 48, "8A": 32, "total": 224},
            "true_lvds_channels": {"locator": "Table 5-35, A2 and A4, 484-pin FineLine BGA",
                                   "top": {"tx": 20, "rx": 20}, "left": {"tx": 4, "rx": 4},
                                   "right": {"tx": 8, "rx": 8}, "bottom": {"tx": 24, "rx": 24}},
        },
        "f484_comparison": comparison,
        "pins": pins,
    }
    head = json.dumps({key: value for key, value in data.items() if key != "pins"}, indent=1)
    body = ",\n".join("  " + json.dumps(pin, separators=(", ", ": ")) for pin in pins)
    PINOUT.write_text(f'{head[:-2]},\n "pins": [\n{body}\n ]\n}}\n', encoding="utf-8", newline="\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="fail on stale generated files; never write")
    parser.add_argument("--derive", type=Path, metavar="DIR",
                        help="rebuild evidence/pinout.json from the cached vendor .txt files in DIR")
    args = parser.parse_args()
    if args.derive:
        if args.check:
            parser.error("--derive rewrites evidence; it cannot be combined with --check")
        derive(args.derive)
    data = json.loads(PINOUT.read_text(encoding="utf-8"))
    for target, text in ((PART, render_part(data)), (ROOT / FOOTPRINT, render_footprint())):
        if args.check:
            if not target.is_file() or target.read_text(encoding="utf-8") != text:
                raise SystemExit(f"stale generated file: {target}")
        else:
            target.parent.mkdir(exist_ok=True)
            target.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
