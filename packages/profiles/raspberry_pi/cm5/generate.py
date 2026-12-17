"""Deterministically render passive CM5 carrier sockets from reviewed pin facts.

No download, PDF heuristics or inferred firmware/mux behavior in generation.
The source PDF and reference ZIP stay in ignored cache/; pinout.json is the
authoritative compact table. This is not an active Compute Module device model.
"""
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parent
FOOTPRINT = "footprints/Connector_Hirose_DF40.pretty/Hirose_DF40C-100DS-0.4V_2x50_P0.4mm.kicad_mod"
PREFIX = {"GND": "GND", "5V (Input)": "V5", "CM5_3.3V (Output)": "V3V3", "CM5_1.8V (Output)": "V1V8"}
POWER = {"5V (Input)", "GPIO_VREF", "CM5_3.3V (Output)", "CM5_1.8V (Output)", "VBAT"}
LIMITS = {
    "5V (Input)": " voltage_min = 4.75V; voltage_max = 5.25V; absolute_min = -0.5V; absolute_max = 6.0V;",
    "GPIO_VREF": " absolute_min = -0.5V; absolute_max = 3.6V;",
    "VBAT": " voltage_min = 2.5V; voltage_max = 3.5V;",
}


def pin_name(row):
    signal = row["signal"]
    if signal in PREFIX:
        return f'{PREFIX[signal]}_{row["cm5_pin"]}'
    name = signal.replace("-", "_")
    if not name.replace("_", "").isalnum():
        raise ValueError(f"unexpected signal spelling: {signal!r}")
    return name


def render(data, offset, name):
    rows = data["pins"]
    if [row["cm5_pin"] for row in rows] != list(range(1, 201)):
        raise ValueError("CM5 pin table must contain every pin 1..200 exactly once")
    if len({pin_name(row) for row in rows}) != 200:
        raise ValueError("CM5 exported pin names must be unique")
    source = data["source"]
    lines = [
        "// Generated from evidence/pinout.json by generate.py.",
        "// Carrier socket, not an active CM5 device model; signal contacts are passive.",
        "// MPN: Amphenol 10164227-1001A1RLF (1.5 mm stacking), the receptacle the CM5 datasheet names.",
        "// Local socket numbers always run 1..100. The land pattern file keeps its DF40C name; see README.",
        f"part {name} {{",
        '    category = "connector.compute_module.cm5";',
        '    manufacturer = "Amphenol";',
        f'    footprint = "{FOOTPRINT}";',
        '    source_document = "Raspberry Pi Compute Module 5 datasheet";',
        '    source_location = "Table 4, printed pages 17-22; CM5IO revision 2 PCB establishes socket orientation";',
        f'    source_url = "{source["url"]}";',
        f'    source_checksum = "sha256:{source["sha256"]}";',
    ]
    for row in rows[offset:offset + 100]:
        n, signal = row["cm5_pin"], row["signal"]
        domain = "ground" if signal == "GND" else "power" if signal in POWER else "digital"
        direction = "input" if signal in {"5V (Input)", "GPIO_VREF"} else "passive"
        policy = "required" if signal in {"GND", "5V (Input)", "GPIO_VREF"} else "optional"
        note = f' // {row["note"]}' if "note" in row else ""
        lines.append(f'    pin {pin_name(row)} {{ number = "{n-offset}"; domains = "{domain}"; '
                     f'directions = "{direction}"; connection = "{policy}";{LIMITS.get(signal, "")} }}{note}')
    return "\n".join([*lines, "}", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on stale generated files; never write")
    args = parser.parse_args()
    data = json.loads((ROOT / "evidence/pinout.json").read_text(encoding="utf-8"))
    for offset, name, filename in [(0, "CM5_GPIO_SOCKET", "gpio_socket.copper"),
                                   (100, "CM5_HS_SOCKET", "high_speed_socket.copper")]:
        target = ROOT / filename
        text = render(data, offset, name)
        if args.check:
            if target.read_text(encoding="utf-8") != text:
                raise SystemExit(f"stale generated file: {target}")
        else:
            target.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
