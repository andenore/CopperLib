"""CM5 SDR carrier power, memory and connector parts: ADP1755 LDO, W25Q32JV flash,
DF01S bridge, TE 1-2199230-4 M.2 Key M socket, JST BM04B-SRSS-TB fan header and
Panasonic 16SVPF560MX OS-CON capacitor."""
import json
import os
import re
from pathlib import Path

import pytest

from copper_cli import audit_footprints, compile_board, pins

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "packages/parts"
LIB = "github.com/andenore/CopperLib/packages/parts"
# KiCad library footprints come from the pinned kicad-footprints checkout
# (7ebfa6b23cc292a56f751b7b5f4a0e12eeef69dd). Set KICAD10_FOOTPRINT_DIR to it;
# the ignored smoke cache is used when present.
_SMOKE_CACHE = ROOT / "cache/sdr-power/smoke/.copper-cache/pkg/0c22bbbc033f71e79d6d"
KICAD_FOOTPRINTS = Path(os.environ.get("KICAD10_FOOTPRINT_DIR", _SMOKE_CACHE))

# package -> (export, pin count, footprint)
PACKAGES = {
    "analog-devices/adp1755": ("ADP1755ACPZ", 17, "Package_CSP:LFCSP-16-1EP_4x4mm_P0.65mm_EP2.1x2.1mm"),
    "winbond/w25q32jv": ("W25Q32JVSSIQ", 8, "Package_SO:SOIC-8_5.23x5.23mm_P1.27mm"),
    "vishay/df01s": ("DF01S", 4, "footprints/Vishay_DFS.kicad_mod"),
    "te/m2-key-m-2199230": ("TE_1_2199230_4", 68, "footprints/TE_2199230_M2_KeyM_4.2H.kicad_mod"),
    "jst/sh-bm04b-srss-tb": ("JST_BM04B_SRSS_TB", 5, "Connector_JST:JST_SH_BM04B-SRSS-TB_1x04-1MP_P1.00mm_Vertical"),
    "panasonic/oscon-svpf": ("OSCON_16SVPF560MX", 2, "footprints/Panasonic_OSCON_E10.kicad_mod"),
}

SPOT_CHECKS = {
    "analog-devices/adp1755": {"VIN_1": "1", "EN": "4", "PG": "5", "GND": "6", "SS": "7", "NC": "8",
                               "ADJ": "9", "VOUT_10": "10", "VOUT_14": "14", "VIN_16": "16", "EPAD": "17"},
    "winbond/w25q32jv": {"CS_N": "1", "DO_IO1": "2", "WP_N_IO2": "3", "GND": "4", "DI_IO0": "5",
                         "CLK": "6", "HOLD_N_IO3": "7", "VCC": "8"},
    "vishay/df01s": {"PLUS": "1", "AC_2": "2", "AC_3": "3", "MINUS": "4"},
    "te/m2-key-m-2199230": {"GND_1": "1", "P3V3_2": "2", "PERN3": "5", "DAS_DSS_N_LED1_N": "10",
                            "PETP3": "13", "DEVSLP": "38", "PERN0_SATA_B_P": "41", "PETP0_SATA_A_P": "49",
                            "PERST_N": "50", "CLKREQ_N": "52", "REFCLKN": "53", "PEWAKE_N": "54",
                            "REFCLKP": "55", "NC_67": "67", "SUSCLK": "68", "PEDET": "69", "P3V3_74": "74",
                            "GND_75": "75", "MP": "MP"},
    "jst/sh-bm04b-srss-tb": {"P1": "1", "P2": "2", "P3": "3", "P4": "4", "MP": "MP"},
    "panasonic/oscon-svpf": {"PLUS": "1", "MINUS": "2"},
}

PIN = re.compile(r'pin (\w+) \{ number = "([^"]+)"')
PAD = re.compile(r'\(pad\s+"?([^"\s]*)"?\s+(smd|thru_hole|np_thru_hole|connect)\b')
M2_GND = {1, 3, 9, 15, 21, 27, 33, 39, 45, 51, 57, 71, 73, 75}
M2_3V3 = {2, 4, 12, 14, 16, 18, 70, 72, 74}


def part_pins(package):
    return PIN.findall((PARTS / package / "part.copper").read_text(encoding="utf-8"))


def footprint_path(package):
    footprint = PACKAGES[package][2]
    if footprint.startswith("footprints/"):
        return PARTS / package / footprint
    library, name = footprint.split(":")
    path = KICAD_FOOTPRINTS / f"{library}.pretty" / f"{name}.kicad_mod"
    if not path.is_file():
        pytest.skip("set KICAD10_FOOTPRINT_DIR to the pinned kicad-footprints checkout")
    return path


def pad_numbers(path):
    """Named copper pads; unnamed paste windows and NPTH holes are not pins."""
    return {name for name, kind in PAD.findall(path.read_text(encoding="utf-8"))
            if name and kind != "np_thru_hole"}


def fixture(package):
    return f'''board PowerFixture {{
    import p "{LIB}/{package}";
    component U1: p.{PACKAGES[package][0]};
}}'''


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_pin_count_and_uniqueness(package):
    found = part_pins(package)
    assert len(found) == PACKAGES[package][1]
    assert len({name for name, _ in found}) == len(found)
    assert len({number for _, number in found}) == len(found)
    assert SPOT_CHECKS[package].items() <= dict(found).items()


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_footprint_pads_equal_pins(package):
    source = (PARTS / package / "part.copper").read_text(encoding="utf-8")
    assert f'footprint = "{PACKAGES[package][2]}";' in source
    assert pad_numbers(footprint_path(package)) == {number for _, number in part_pins(package)}


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_evidence_hash_matches_part(package):
    source = (PARTS / package / "part.copper").read_text(encoding="utf-8")
    evidence = json.loads((PARTS / package / "evidence/source.json").read_text(encoding="utf-8"))
    checksum = re.search(r'source_checksum = "sha256:([0-9a-f]{64})"', source).group(1)
    recorded = evidence.get("source_sha256") or evidence["sources"]["application_spec"]["sha256"]
    assert checksum == recorded
    assert (PARTS / package / "README.md").is_file()


def test_m2_key_m_pin_map():
    found = {int(number): name for name, number in part_pins("te/m2-key-m-2199230") if number != "MP"}
    assert set(found) == set(range(1, 76)) - set(range(59, 67))
    assert {n for n, name in found.items() if name.startswith("GND_")} == M2_GND
    assert {n for n, name in found.items() if name.startswith("P3V3_")} == M2_3V3
    for lane, (rn, rp, tn, tp) in {3: (5, 7, 11, 13), 2: (17, 19, 23, 25), 1: (29, 31, 35, 37),
                                   0: (41, 43, 47, 49)}.items():
        assert found[rn].startswith(f"PERN{lane}") and found[rp].startswith(f"PERP{lane}")
        assert found[tn].startswith(f"PETN{lane}") and found[tp].startswith(f"PETP{lane}")


def test_m2_footprint_geometry():
    text = footprint_path("te/m2-key-m-2199230").read_text(encoding="utf-8")
    lands = {int(n): (float(x), float(y)) for n, x, y in
             re.findall(r'\(pad "(\d+)" smd rect \(at ([-\d.]+) ([-\d.]+)\) \(size 0\.3 1\.5\)', text)}
    assert set(lands) == set(range(1, 76)) - set(range(59, 67))
    for n, (x, y) in lands.items():
        assert x == pytest.approx(-9.25 + (n - 1) * 0.25)
        assert y == pytest.approx(-1.55 if n % 2 else 1.09)
    assert '(at -11 0) (size 1.1 1.1) (drill 1.1)' in text
    assert '(at 11 0) (size 1.6 1.6) (drill 1.6)' in text
    assert text.count('(pad "MP" smd rect') == 2


def test_dfs_footprint_within_vishay_span():
    text = footprint_path("vishay/df01s").read_text(encoding="utf-8")
    lands = re.findall(r'\(pad "\d" smd rect \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\)', text)
    assert len(lands) == 4
    span = max(abs(float(y)) + float(h) / 2 for _, y, _, h in lands) * 2
    assert span <= 10.26 + 1e-9
    assert all(float(w) >= 1.20 and float(h) >= 1.52 for *_, w, h in lands)


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_compiler_reads_the_part(package):
    export, count, _ = PACKAGES[package]
    board = compile_board(fixture(package))
    compiled = pins(board, f"p.{export}")
    assert compiled == dict(part_pins(package))
    assert len(compiled) == count


@pytest.mark.parametrize("package", sorted(PACKAGES))
def test_footprint_audit_matches_pins(package):
    footprint = PACKAGES[package][2]
    if footprint.startswith("footprints/"):
        audit = audit_footprints(fixture(package))
    else:
        if not KICAD_FOOTPRINTS.is_dir():
            pytest.skip("set KICAD10_FOOTPRINT_DIR to the pinned kicad-footprints checkout")
        audit = audit_footprints(fixture(package), KICAD_FOOTPRINTS, strict=False)
    assert audit["passed"], [entry["errors"] for entry in audit["entries"]]
