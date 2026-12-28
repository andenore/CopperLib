"""SDR clock squarer parts: ASVTX-13 and Taitien TY clipped-sine VCTCXOs, SN74LVC1GU04 unbuffered inverter."""
import json
import os
import re
from pathlib import Path

import pytest

from copper_cli import audit_footprints, check, compile_board, part, pins

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "packages/parts"
LIB = "github.com/andenore/CopperLib/packages"
KICAD_FOOTPRINTS = Path(os.environ.get("KICAD10_FOOTPRINT_DIR", "/usr/share/kicad/footprints"))

# package -> (export, footprint)
PACKAGES = {
    "abracon/asvtx-13": ("ASVTX_13_D_38_400MHZ_I05_T", "footprints/Abracon_ASVTX-13_2.0x1.6mm.kicad_mod"),
    "taitien/ty": ("TYEAACSANF_38_400000", "footprints/Taitien_TY_2.5x2.0mm.kicad_mod"),
    "ti/sn74lvc1gu04": ("SN74LVC1GU04DBVR", "Package_TO_SOT_SMD:SOT-23-5"),
}

# Pin numbers as printed: ASVTX-13 p3 pin connection; TY pin function table; SN74LVC1GU04 SCES215Y p3 DBV.
SPOT_CHECKS = {
    "abracon/asvtx-13": {"VCON": "1", "GND": "2", "OUT": "3", "VDD": "4"},
    "taitien/ty": {"VCON": "1", "GND": "2", "OUT": "3", "VDD": "4"},
    "ti/sn74lvc1gu04": {"NC": "1", "A": "2", "GND": "3", "Y": "4", "VCC": "5"},
}

PIN = re.compile(r'pin (\w+) \{ number = "(\d+)"')
PAD = re.compile(r'\(pad "([^"]*)" smd \w+ \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\)')


def source(package):
    return (PARTS / package / "part.copper").read_text(encoding="utf-8")


def evidence(package):
    return json.loads((PARTS / package / "evidence/source.json").read_text(encoding="utf-8"))


def part_pins(package):
    return dict(PIN.findall(source(package)))


def fixture(package):
    return f'''board SquarerFixture {{
    import p "{LIB}/parts/{package}";
    component U1: p.{PACKAGES[package][0]};
}}'''


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_pins_match_evidence_and_data_sheet(package):
    declared = part_pins(package)
    assert declared == SPOT_CHECKS[package]
    assert {name: str(number) for number, name, *_ in evidence(package)["pins"]} == declared


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_compiler_reads_the_part_and_its_source(package):
    export, footprint = PACKAGES[package]
    board = compile_board(fixture(package))
    assert pins(board, f"p.{export}") == SPOT_CHECKS[package]
    definition = part(board, f"p.{export}")
    record = evidence(package)
    assert definition["source"]["checksum"] == "sha256:" + record["local_source_sha256"]
    assert definition["source"]["url"] == record["source_url"]
    (bound,) = definition["footprints"]
    assert bound.endswith(footprint.split("/")[-1])


def test_oscillator_land_and_pin_order_follow_page_3():
    path = PARTS / "abracon/asvtx-13" / PACKAGES["abracon/asvtx-13"][1]
    land = {n: tuple(map(float, rest)) for n, *rest in PAD.findall(path.read_text(encoding="utf-8"))}
    # p3: 0.6 x 0.8 lands, 1.2 mm between columns, 0.4 mm between rows; pin 1 lower left, CCW.
    assert land == {"1": (-0.9, 0.6, 0.6, 0.8), "2": (0.9, 0.6, 0.6, 0.8),
                    "3": (0.9, -0.6, 0.6, 0.8), "4": (-0.9, -0.6, 0.6, 0.8)}
    assert evidence("abracon/asvtx-13")["package"]["height_mm_max"] == 0.8
    assert "height = 0.8 mm;" in source("abracon/asvtx-13")


def test_taitien_land_pin_order_and_limits():
    path = PARTS / "taitien/ty" / PACKAGES["taitien/ty"][1]
    land = {n: tuple(map(float, rest)) for n, *rest in PAD.findall(path.read_text(encoding="utf-8"))}
    # Solder pad layout: 0.80 x 0.90 lands on 2.05 x 1.45 mm centres; pin 1 lower left, CCW.
    assert land == {"1": (-1.025, 0.725, 0.8, 0.9), "2": (1.025, 0.725, 0.8, 0.9),
                    "3": (1.025, -0.725, 0.8, 0.9), "4": (-1.025, -0.725, 0.8, 0.9)}
    osc = source("taitien/ty")
    assert "height = 0.8 mm;" in osc  # 0.70 +/-0.10 mm
    assert re.search(r"pin VCON \{[^}]*voltage_min = 0\.5V; voltage_max = 2\.5V; \}", osc)
    assert re.search(r"pin VDD \{[^}]*voltage_min = 2\.66V; voltage_max = 3\.465V; \}", osc)
    assert not re.search(r"pin \w+ \{[^}]*absolute_max", osc)


def test_recorded_limits():
    osc = source("abracon/asvtx-13")
    assert re.search(r"pin VCON \{[^}]*voltage_min = 0\.5V; voltage_max = 2\.5V; \}", osc)
    assert re.search(r"pin VDD \{[^}]*voltage_min = 3\.135V; voltage_max = 3\.465V; \}", osc)
    assert not re.search(r"pin \w+ \{[^}]*absolute_max", osc)  # the data sheet gives no maximum ratings
    inv = source("ti/sn74lvc1gu04")
    assert re.search(r"pin VCC \{[^}]*voltage_min = 1\.65V; voltage_max = 5\.5V; absolute_max = 6\.5V;", inv)
    assert re.search(r"pin NC \{ number = \"1\"; connection = do_not_connect; \}", inv)


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_footprint_audit_matches_pins(package):
    footprint = PACKAGES[package][1]
    if footprint.startswith("footprints/"):
        audit = audit_footprints(fixture(package))
    else:
        if not KICAD_FOOTPRINTS.is_dir():
            pytest.skip("set KICAD10_FOOTPRINT_DIR to a kicad-footprints checkout")
        audit = audit_footprints(fixture(package), KICAD_FOOTPRINTS, strict=False)
    assert audit["passed"], [entry["errors"] for entry in audit["entries"]]


def test_squarer_smoke_board_passes_erc():
    board = f'''board SquarerSmoke {{
    import osc "{LIB}/parts/abracon/asvtx-13";
    import inv "{LIB}/parts/ti/sn74lvc1gu04";
    import passives "{LIB}/generic/passives";
    component Y1: osc.ASVTX_13_D_38_400MHZ_I05_T;
    component U1: inv.SN74LVC1GU04DBVR;
    component C1: passives.CAPACITOR {{ value = 10nF; footprint = "Capacitor_SMD:C_0402_1005Metric"; role = decoupling; decouples = "Y1.VDD"; }}
    component C2: passives.CAPACITOR {{ value = 10nF; footprint = "Capacitor_SMD:C_0402_1005Metric"; }}
    component C3: passives.CAPACITOR {{ value = 100nF; footprint = "Capacitor_SMD:C_0402_1005Metric"; role = decoupling; decouples = "U1.VCC"; }}
    component R1: passives.RESISTOR {{ value = 1Mohm; footprint = "Resistor_SMD:R_0402_1005Metric"; }}
    component R2: passives.RESISTOR {{ value = 1kohm; footprint = "Resistor_SMD:R_0402_1005Metric"; }}
    component R3: passives.RESISTOR {{ value = 10kohm; footprint = "Resistor_SMD:R_0402_1005Metric"; }}
    component R4: passives.RESISTOR {{ value = 10kohm; footprint = "Resistor_SMD:R_0402_1005Metric"; }}
    net V3P3 {{ Y1.VDD; U1.VCC; C1.P1; C3.P1; R3.P1; }}
    net GND {{ Y1.GND; U1.GND; C1.P2; C3.P2; R4.P2; }}
    net VCTRL {{ Y1.VCON; R3.P2; R4.P1; }}
    net TCXO_OUT {{ Y1.OUT; C2.P1; }}
    net SQ_IN {{ C2.P2; U1.A; R1.P1; }}
    net SQ_OUT {{ U1.Y; R1.P2; R2.P1; }}
    net CLK38M4 {{ R2.P2; }}
    supply V3P3 {{ voltage = 3.3V; external = true; }}
    supply GND {{ voltage = 0V; external = true; }}
}}'''
    compile_board(board)
    errors = [item for item in check(board) if item.get("severity") == "error"]
    assert errors == []
