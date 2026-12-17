"""SDR clock-tree parts: AD5621 DAC, ADF4002 PLL, Si53304 buffer, AST3TDA VCTCXO."""
import json
import os
import re
from pathlib import Path

import pytest

from copper_cli import audit_footprints, check, compile_board, pins

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "packages/parts"
LIB = "github.com/andenore/CopperLib/packages/parts"
KICAD_FOOTPRINTS = Path(os.environ.get("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints"))

# package -> (export, pin count, footprint, pad numbers of a KiCad footprint)
PACKAGES = {
    "analog-devices/ad5621": ("AD5621BKSZ", 6, "Package_TO_SOT_SMD:SOT-363_SC-70-6"),
    "analog-devices/adf4002": ("ADF4002BCPZ", 21, "footprints/ADI_CP-20-6_LFCSP_4x4mm_EP2.2mm.kicad_mod"),
    "skyworks/si53304": ("SI53304_B_GM", 33, "footprints/Skyworks_32-QFN_5x5mm_P0.5mm_EP2.25mm.kicad_mod"),
    "abracon/ast3tda": ("AST3TDA_0000_T5", 4, "footprints/Abracon_AST3TDA_7.0x5.0mm.kicad_mod"),
}

SPOT_CHECKS = {
    "analog-devices/ad5621": {"SYNC_N": "1", "SCLK": "2", "SDIN": "3", "VDD": "4", "GND": "5", "VOUT": "6"},
    "analog-devices/adf4002": {"CPGND": "1", "RFINB": "4", "RFINA": "5", "REFIN": "8", "CE": "11",
                               "LE": "14", "MUXOUT": "15", "VP": "18", "RSET": "19", "CP": "20", "EP": "21"},
    "skyworks/si53304": {"OE0": "1", "Q0": "5", "VDD": "7", "CLK_SEL": "8", "CLK0": "10", "CLK0b": "11",
                         "CLK1": "14", "VREF": "17", "VDDOA": "18", "VDDOB": "19", "Q5": "21", "Q1": "32",
                         "GND_PAD": "33"},
    "abracon/ast3tda": {"VC": "1", "GND": "2", "OUT": "3", "VDD": "4"},
}

PIN = re.compile(r'pin (\w+) \{ number = "(\d+)"')
PAD = re.compile(r'\(pad "([^"]*)" smd \w+ \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\) \(layers ([^)]*)\)')


def source(package):
    return (PARTS / package / "part.copper").read_text(encoding="utf-8")


def part_pins(package):
    return PIN.findall(source(package))


def pads(path):
    return PAD.findall(path.read_text(encoding="utf-8"))


def copper_pad_numbers(path):
    return {number for number, *_, layers in pads(path) if '"F.Cu"' in layers}


def fixture(package):
    export = PACKAGES[package][0]
    return f'''board ClockFixture {{
    import p "{LIB}/{package}";
    component U1: p.{export};
}}'''


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_pin_names_and_numbers_are_unique_and_complete(package):
    _, count, _ = PACKAGES[package]
    found = part_pins(package)
    names = [name for name, _ in found]
    numbers = [number for _, number in found]
    assert len(found) == count
    assert len(set(names)) == count and len(set(numbers)) == count
    assert sorted(numbers, key=int) == [str(n) for n in range(1, count + 1)]


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_pins_match_evidence_and_spot_checks(package):
    evidence = json.loads((PARTS / package / "evidence/source.json").read_text(encoding="utf-8"))
    declared = {name: number for name, number in part_pins(package)}
    assert {str(n): name for n, name, *_ in evidence["pins"]} == {v: k for k, v in declared.items()}
    for name, number in SPOT_CHECKS[package].items():
        assert declared[name] == number, name
    assert f'sha256:{evidence["local_source_sha256"]}' in source(package)


@pytest.mark.parametrize("package", [p for p, (_, _, fp) in PACKAGES.items() if fp.startswith("footprints/")])
def test_authored_footprint_pads_equal_part_pins(package):
    _, count, footprint = PACKAGES[package]
    path = PARTS / package / footprint
    assert f'footprint = "{footprint}";' in source(package)
    assert copper_pad_numbers(path) == {number for _, number in part_pins(package)}
    # Exactly one copper land per pin number.
    copper = [number for number, *_, layers in pads(path) if '"F.Cu"' in layers]
    assert len(copper) == count


def test_qfn_lands_follow_the_manufacturer_rules():
    adf = {n: (float(x), float(y), float(w), float(h)) for n, x, y, w, h, _ in
           pads(PARTS / "analog-devices/adf4002" / PACKAGES["analog-devices/adf4002"][2]) if n}
    # ADF4002 p18: 0.60 x 0.25 package land + 0.1 / 0.05 mm, centred; >= 0.25 mm to the thermal land.
    assert adf["1"] == (-1.7, -1.0, 0.7, 0.3) and adf["20"] == (-1.0, -1.7, 0.3, 0.7)
    assert 1.7 - 0.35 - adf["21"][2] / 2 >= 0.25 - 1e-9 and adf["21"][2] >= 2.1
    si = {n: (float(x), float(y), float(w), float(h)) for n, x, y, w, h, _ in
          pads(PARTS / "skyworks/si53304" / PACKAGES["skyworks/si53304"][2]) if n}
    # Si5330x Table 7.2: C1 = C2 4.52-4.62, X1 0.20-0.30, Y1 0.59-0.69, X2 = Y2 2.20-2.30.
    assert 4.52 <= 2 * abs(si["1"][0]) <= 4.62 and 4.52 <= 2 * abs(si["9"][1]) <= 4.62
    assert 0.20 <= si["1"][3] <= 0.30 and 0.59 <= si["1"][2] <= 0.69
    assert 2.20 <= si["33"][2] <= 2.30
    paste = [p for p in pads(PARTS / "skyworks/si53304" / PACKAGES["skyworks/si53304"][2]) if not p[0]]
    assert sorted((float(x), float(y), float(w)) for _, x, y, w, *_ in paste) == [
        (-0.575, -0.575, 0.75), (-0.575, 0.575, 0.75), (0.575, -0.575, 0.75), (0.575, 0.575, 0.75)]


def test_oscillator_land_and_pin_order_follow_page_4():
    land = {n: (float(x), float(y), float(w), float(h)) for n, x, y, w, h, _ in
            pads(PARTS / "abracon/ast3tda" / PACKAGES["abracon/ast3tda"][2])}
    assert land == {"1": (-2.54, 2.1, 1.5, 1.2), "2": (2.54, 2.1, 1.5, 1.2),
                    "3": (2.54, -2.1, 1.5, 1.2), "4": (-2.54, -2.1, 1.5, 1.2)}


def test_control_voltage_never_exceeds_the_oscillator_rating():
    text = source("abracon/ast3tda")
    assert re.search(r"pin VC \{[^}]*voltage_max = 3\.3V; absolute_max = 3\.3V;", text)


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_compiler_reads_the_part(package):
    export, count, footprint = PACKAGES[package]
    board = compile_board(fixture(package))
    assert pins(board, f"p.{export}") == {name: number for name, number in part_pins(package)}
    assert len(pins(board, f"p.{export}")) == count


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_footprint_audit_matches_pins(package):
    footprint = PACKAGES[package][2]
    if footprint.startswith("footprints/"):
        audit = audit_footprints(fixture(package))
    else:
        if not KICAD_FOOTPRINTS.is_dir():
            pytest.skip("set KICAD10_FOOTPRINT_DIR to a kicad-footprints checkout")
        audit = audit_footprints(fixture(package), KICAD_FOOTPRINTS, strict=False)
    assert audit["passed"], [entry["errors"] for entry in audit["entries"]]


def test_clock_tree_fixture_passes_erc():
    board = f'''board ClockTree {{
    import osc "{LIB}/abracon/ast3tda";
    import dac "{LIB}/analog-devices/ad5621";
    import pll "{LIB}/analog-devices/adf4002";
    import buf "{LIB}/skyworks/si53304";
    component Y1: osc.AST3TDA_0000_T5;
    component U1: dac.AD5621BKSZ;
    component U2: pll.ADF4002BCPZ;
    component U3: buf.SI53304_B_GM;
    net V3P3 {{ Y1.VDD; U1.VDD; U2.AVDD*; U2.DVDD*; U2.VP; U3.VDD; }}
    net V1P8 {{ U3.VDDOA; U3.VDDOB; }}
    net GND {{ Y1.GND; U1.GND; U2.CPGND; U2.AGND*; U2.DGND*; U2.EP; U3.GND; U3.GND_PAD; }}
    net VCTRL {{ U1.VOUT; Y1.VC; }}
    net CLK38M4 {{ Y1.OUT; U3.CLK0; }}
    net CLK0_BIAS {{ U3.CLK0b; U3.VREF; }}
    supply V3P3 {{ voltage = 3.3V; external = true; }}
    supply V1P8 {{ voltage = 1.8V; external = true; }}
    supply GND {{ voltage = 0V; external = true; }}
}}'''
    errors = [item for item in check(board) if item.get("severity") == "error"]
    assert errors == []
