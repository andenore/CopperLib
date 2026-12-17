"""Altera Cyclone V E 5CEA4 F23 (484-ball FBGA): ball map, footprint and supply counts against the pin-out evidence."""
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest
from copper_cli import audit_footprints, compile_board, part

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "packages/parts/intel/5cea4f23"
DATA = json.loads((PACKAGE / "evidence/pinout.json").read_text(encoding="utf-8"))
SOURCES = json.loads((PACKAGE / "evidence/sources.json").read_text(encoding="utf-8"))
FOOTPRINT = PACKAGE / "footprints/Altera_FBGA-484_23x23mm_P1.0mm_NSMD0.38.kicad_mod"
VENDOR = ROOT / "cache/5cea4/src/5ceba4.txt"
BOARD = ('board T { import fpga "github.com/andenore/CopperLib/packages/parts/intel/5cea4f23"; '
         'component U: fpga.CYCLONE_5CEA4F23; }')
# JEDEC BGA rows: A..AB without I, O, Q, S, X, Z.
ROWS = [row for row in "ABCDEFGHJKLMNPRTUVWY"] + ["AA", "AB"]
GRID = {f"{row}{column}" for row in ROWS for column in range(1, 23)}
BANKS = ("2A", "3A", "3B", "4A", "5A", "5B", "7A", "8A")


def fpga():
    return part(compile_board(BOARD), "fpga.CYCLONE_5CEA4F23")


def expected_name(row):
    function, ball = row["function"], row["ball"]
    if function == "IO":
        return f"IO_{row['bank']}_{ball}"
    if function == "RREF_TL":
        return "RREF"
    if function in ("GND", "DNU", "NC") or (function.startswith("VCC") and function != "VCCBAT"):
        return f"{function}_{ball}"
    return function


def group(name):
    return re.sub(r"_(?:[A-Z]{1,2}\d{1,2})$", "", name)


def test_grid_letters_and_484_unique_balls():
    assert len(ROWS) == 22 and not set("IOQSXZ") & set("".join(ROWS))
    item = fpga()
    numbers = [pin["number"] for pin in item["pins"].values()]
    assert len(numbers) == 484 and set(numbers) == GRID
    # part() keys pins by name: 484 keys means no name repeats.
    assert len(item["pins"]) == 484
    assert sorted(row["ball"] for row in DATA["pins"]) == sorted(GRID)


def test_part_pins_equal_pinout_evidence():
    compiled = {name: pin["number"] for name, pin in fpga()["pins"].items()}
    assert compiled == {expected_name(row): row["ball"] for row in DATA["pins"]}


def test_footprint_pads_equal_part_pins_and_follow_the_package_drawing():
    report = audit_footprints(BOARD)
    assert report["entries"][0]["passed"] and not report["entries"][0]["errors"]
    pads = {name: (float(x), float(y), float(size)) for name, x, y, size in re.findall(
        r'\(pad "(\w+)" smd circle \(at (\S+) (\S+)\) \(size (\S+) \S+\)', FOOTPRINT.read_text(encoding="utf-8"))}
    assert set(pads) == {pin["number"] for pin in fpga()["pins"].values()}
    # 04R-00434: D = E = 23.00 BSC, e = 1.00 BSC, 22 x 22 full array, A1 top left (top view).
    # AN 114 Table 3: 1.00 mm wirebond, 0.38 mm NSMD land.
    for ball, (x, y, size) in pads.items():
        row, column = re.fullmatch(r"([A-Z]+)(\d+)", ball).groups()
        assert size == 0.38
        assert (round(x, 3), round(y, 3)) == (round(-10.5 + int(column) - 1, 3), round(-10.5 + ROWS.index(row), 3))
    assert re.search(r'fp_rect \(start -11\.5 -11\.5\) \(end 11\.5 11\.5\).*F\.Fab', FOOTPRINT.read_text(encoding="utf-8"))


def test_io_per_bank_matches_pinout_file_and_handbook():
    pins = fpga()["pins"]
    io = Counter(name.split("_")[1] for name in pins if name.startswith("IO_"))
    totals = DATA["source_totals"]
    assert io == totals["io_per_bank"]
    handbook = {bank: DATA["handbook_cross_check"]["io_per_bank"][bank] for bank in BANKS}
    assert io == handbook == {"2A": 16, "3A": 16, "3B": 32, "4A": 48, "5A": 16, "5B": 16, "7A": 48, "8A": 32}
    assert sum(io.values()) == totals["user_io"] == 224


def test_supply_ground_and_special_counts_match_pinout_file():
    functions = DATA["source_totals"]["functions"]
    names = Counter(group(name) for name in fpga()["pins"] if not name.startswith("IO_"))
    renamed = {"RREF": "RREF_TL", "AS_DATA0": "AS_DATA0,ASDO"}
    assert {renamed.get(name, name): count for name, count in names.items()} == functions
    assert functions["GND"] == 102 and functions["VCC"] == 26 and functions["NC"] == 34 and functions["DNU"] == 4
    assert sum(count for name, count in functions.items() if name.startswith("VCCIO")) == 34
    assert sum(count for name, count in functions.items() if name.startswith("VCCPD")) == 16


def test_lvds_channels_per_side_match_handbook():
    sides = {"L": "left", "R": "right", "T": "top", "B": "bottom"}
    count = Counter()
    for row in DATA["pins"]:
        if "lvds" in row:
            count[(sides[row["lvds"]["channel"][0]], row["lvds"]["kind"])] += 1
    assert all(row["function"] == "IO" for row in DATA["pins"] if "lvds" in row)
    assert sum(row["function"] == "IO" and "lvds" in row for row in DATA["pins"]) == 224
    table = DATA["handbook_cross_check"]["true_lvds_channels"]
    # Each channel is a p/n ball pair.
    assert {key: value // 2 for key, value in count.items()} == {
        (side, kind): table[side][kind] for side in sides.values() for kind in ("tx", "rx")}


def test_supply_limits_and_connection_policies():
    pins = fpga()["pins"]
    limits = lambda name: tuple(float(pins[name]["profile"]["voltage"][bound]["value"]) for bound in ("minimum", "maximum"))
    expected = {"VCC": (1.07, 1.13), "VCC_AUX": (2.375, 2.625), "VCCA_FPLL": (2.375, 2.625), "VCCIO": (1.14, 3.465),
                "VCCPD": (2.375, 3.465), "VCCPGM": (1.71, 3.465), "VCCBAT": (1.2, 3.0)}
    for name, pin in pins.items():
        if (pin["profile"] or {}).get("domains") == ["power"]:
            family = next(key for key in sorted(expected, key=len, reverse=True) if name.startswith(key))
            assert limits(name) == expected[family], name
            assert pin["connection_policy"] == "required"
    policy = lambda name: pins[name]["connection_policy"]
    for name in ("MSEL0", "MSEL1", "MSEL2", "MSEL3", "MSEL4", "nCE", "nCONFIG", "nSTATUS", "CONF_DONE", "DCLK",
                 "TCK", "TMS", "TDI", "RREF", *(f"VREFB{bank}N0" for bank in BANKS)):
        assert policy(name) == "required", name
    for name in ("TDO", "AS_DATA0", "AS_DATA1", "AS_DATA2", "AS_DATA3", "nCSO"):
        assert policy(name) == "optional", name
    for name, pin in pins.items():
        if name.startswith(("DNU_", "NC_")):
            assert policy(name) == "do_not_connect" and pin["profile"] is None
        if name.startswith(("GND_", "IO_")):
            assert policy(name) == ("required" if name.startswith("GND_") else "optional")


def test_configuration_jtag_and_clock_balls():
    pins = fpga()["pins"]
    number = lambda name: pins[name]["number"]
    assert [number(f"MSEL{i}") for i in range(5)] == ["L6", "J6", "A2", "E5", "F3"]
    assert (number("nCE"), number("nCONFIG"), number("nSTATUS"), number("CONF_DONE"), number("DCLK")) == (
        "G5", "A4", "H5", "K6", "V3")
    assert (number("TCK"), number("TMS"), number("TDI"), number("TDO")) == ("V5", "P5", "W5", "M5")
    # FPP x8 DATA[7:0], all bank 3A.
    assert [number(name) for name in ("AS_DATA0", "AS_DATA1", "AS_DATA2", "AS_DATA3", "nCSO")] == [
        "AB4", "AB3", "AA5", "T4", "R4"]
    config = {row.get("config"): row["ball"] for row in DATA["pins"] if row.get("config")}
    assert (config["DATA5"], config["DATA6"], config["DATA7"]) == ("U7", "R6", "U8")
    assert all(row["bank"] == "3A" for row in DATA["pins"] if row.get("config", "").startswith("DATA"))
    clocks = {row["clock"]: (row["bank"], row["ball"]) for row in DATA["pins"] if "clock" in row}
    assert clocks == {"CLK0n": ("3B", "M8"), "CLK0p": ("3B", "M9"), "CLK1p": ("3B", "N9"), "CLK1n": ("3B", "P9"),
                      "CLK2n": ("4A", "V14"), "CLK2p": ("4A", "V15"), "CLK3n": ("4A", "V16"), "CLK3p": ("4A", "W16"),
                      "CLK6n": ("5B", "M16"), "CLK6p": ("5B", "N16"), "CLK8p": ("8A", "E10"), "CLK8n": ("8A", "F9"),
                      "CLK9n": ("8A", "F10"), "CLK9p": ("8A", "G10"), "CLK10n": ("7A", "G13"),
                      "CLK10p": ("7A", "H13"), "CLK11n": ("7A", "H15"), "CLK11p": ("7A", "H16")}
    assert (number("RREF"), number("VCCBAT")) == ("A1", "A3")


def test_evidence_hashes_are_consistent():
    (manifest,) = [item for item in SOURCES["sources"] if item["file"] == DATA["source"]["file"]]
    assert manifest["sha256"] == DATA["source"]["sha256"]
    assert fpga()["source"]["checksum"] == "sha256:" + DATA["source"]["sha256"]
    for label, item in DATA["f484_comparison"].items():
        (entry,) = [source for source in SOURCES["sources"] if source["file"] == item["file"]]
        assert entry["sha256"] == item["sha256"], label


@pytest.mark.skipif(not VENDOR.is_file(), reason="vendor pin-out cache/5cea4/src/5ceba4.txt not downloaded")
def test_pinout_evidence_equals_the_cached_vendor_file():
    assert hashlib.sha256(VENDOR.read_bytes()).hexdigest() == DATA["source"]["sha256"]
    lines = VENDOR.read_text(encoding="cp1252").split("\n")
    (start,) = [i for i, line in enumerate(lines)
                if line.startswith("Bank Number") and "F484" in [cell.strip() for cell in line.split("\t")]]
    table = {}
    for line in lines[start + 1:]:
        if line.startswith("Note"):
            break
        cells = [cell.strip().strip('"').strip() for cell in line.split("\t")]
        if len(cells) > 7 and cells[7]:
            table[cells[7]] = (cells[0], cells[2].split(",")[0], cells[4], cells[5])
    recorded = {}
    for row in DATA["pins"]:
        lvds = row.get("lvds")
        channel = f"DIFFIO_{lvds['kind'].upper()}_{lvds['channel']}{lvds['polarity']}" if lvds else ""
        recorded[row["ball"]] = (row.get("bank", ""), row["function"], row.get("config", ""), channel)
    assert table == recorded


def test_generator_is_current():
    subprocess.run([sys.executable, str(PACKAGE / "generate.py"), "--check"], check=True)
