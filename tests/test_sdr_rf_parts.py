"""Pin and land contracts for the SDR RF front-end parts (switch, baluns, ESD, SMA, choke)."""
import json
import re
from pathlib import Path

import pytest

PARTS = Path(__file__).resolve().parents[1] / "packages/parts"

# package, exported part, footprint file inside the package (None: pinned KiCad footprint)
CASES = [
    ("skyworks/sky13374-397lf", "SKY13374_397LF", "footprints/Skyworks_SKY13374-397LF_QFN-12_2x2mm.kicad_mod"),
    ("tdk/hhm1595a1", "HHM1595A1", "footprints/TDK_HHM1595A1_2012.kicad_mod"),
    ("mini-circuits/tcm1-63ax", "TCM1_63AX_PLUS", None),
    ("infineon/esd131-b1", "ESD131_B1_W0201", "footprints/Infineon_WLL-2-3.kicad_mod"),
    ("amphenol/132322", "AMPHENOL_132322", "footprints/Amphenol_132322_SMA_EndLaunch.kicad_mod"),
    ("coilcraft/0603hp", "COILCRAFT_0603HP_R33XJRW", "footprints/Coilcraft_0603HP.kicad_mod"),
    ("murata/lqw18cn", "MURATA_LQW18CNR33J00D", "footprints/Murata_LQW18CN.kicad_mod"),
]

# Pad set of KiCad's RF_Mini-Circuits:Mini-Circuits_DB1627 (pinned kicad-footprints 7ebfa6b),
# checked against Mini-Circuits PL-364: 0.76 x 1.65 mm lands, 1.27 mm pitch, rows 4.83 mm overall.
DB1627_PADS = {"1", "2", "3", "4", "5", "6"}


def _pins(package):
    source = (PARTS / package / "part.copper").read_text(encoding="utf-8")
    return re.findall(r'pin (\w+) \{ number = "(\d+)"', source)


def _pads(package, footprint):
    text = (PARTS / package / footprint).read_text(encoding="utf-8")
    return {number for number in re.findall(r'\(pad "([^"]*)"', text) if number}


@pytest.mark.parametrize("package,symbol,footprint", CASES)
def test_pins_are_unique_and_match_the_footprint(package, symbol, footprint):
    source = (PARTS / package / "part.copper").read_text(encoding="utf-8")
    assert f"part {symbol} {{" in source
    pins = _pins(package)
    names = [name for name, _ in pins]
    numbers = [number for _, number in pins]
    assert len(names) == len(set(names))
    assert len(numbers) == len(set(numbers))
    pads = DB1627_PADS if footprint is None else _pads(package, footprint)
    assert set(numbers) == pads


@pytest.mark.parametrize("package,symbol,footprint", CASES)
def test_evidence_records_the_source_hash_and_pin_map(package, symbol, footprint):
    evidence = json.loads((PARTS / package / "evidence/source.json").read_text(encoding="utf-8"))
    source = (PARTS / package / "part.copper").read_text(encoding="utf-8")
    checksum = re.search(r'source_checksum = "sha256:([0-9a-f]{64})"', source).group(1)
    assert evidence["part"] == symbol
    assert evidence["sha256"] == checksum
    assert {number: name for name, number in _pins(package)} == evidence["pins"]
    assert evidence["production_publishable"] is False


def test_pin_counts():
    counts = {symbol: len(_pins(package)) for package, symbol, _ in CASES}
    assert counts == {"SKY13374_397LF": 13, "HHM1595A1": 6, "TCM1_63AX_PLUS": 6,
                      "ESD131_B1_W0201": 2, "AMPHENOL_132322": 2, "COILCRAFT_0603HP_R33XJRW": 2,
                      "MURATA_LQW18CNR33J00D": 2}


def test_switch_lands_follow_figure_8():
    text = (PARTS / "skyworks/sky13374-397lf/footprints/Skyworks_SKY13374-397LF_QFN-12_2x2mm.kicad_mod").read_text()
    lands = {n: (float(x), float(y), float(w), float(h)) for n, x, y, w, h in re.findall(
        r'\(pad "(\d+)" smd rect \(at ([-\d.]+) ([-\d.]+)\) \(size ([\d.]+) ([\d.]+)\)', text)}
    for number in map(str, range(1, 13)):
        x, y, w, h = lands[number]
        length, width = max(w, h), min(w, h)
        assert (length, width) == (0.44, 0.2)
        # Figure 8: inner land edge 0.710 mm from the package centre.
        assert round(max(abs(x), abs(y)) - length / 2, 3) == 0.71
    assert lands["13"] == (0.0, 0.0, 0.76, 0.76)


def test_sma_lands_follow_the_recommended_layout():
    text = (PARTS / "amphenol/132322/footprints/Amphenol_132322_SMA_EndLaunch.kicad_mod").read_text()
    assert re.search(r'\(pad "1" smd rect \(at 0 2.125\) \(size 1.5 4.25\)', text)
    ground = re.findall(r'\(pad "2" smd rect \(at (-?2.77) 2.275\) \(size 1.5 3.95\) \(layers ([^)]*)\)', text)
    top, bottom = '"F.Cu" "F.Paste" "F.Mask"', '"B.Cu" "B.Mask"'
    assert sorted(ground) == sorted((x, layers) for x in ("-2.77", "2.77") for layers in (top, bottom))
    readme = (PARTS / "amphenol/132322/README.md").read_text(encoding="utf-8")
    assert "bottom" in readme and "1.50 x 3.95" in readme


def test_murata_choke_lands_follow_the_reference_drawing():
    text = (PARTS / "murata/lqw18cn/footprints/Murata_LQW18CN.kicad_mod").read_text(encoding="utf-8")
    lands = [tuple(map(float, m)) for m in re.findall(
        r'\(pad "[12]" smd rect \(at ([-\d.]+) 0\) \(size ([\d.]+) ([\d.]+)\)', text)]
    (x0, length, width), (x1, _, _) = sorted(lands)
    # JLF243A-0196-01 section 12.1: a = 0.86, b = 2.00, c = 0.80.
    assert (round(x1 - x0 - length, 3), round(x1 - x0 + length, 3), width) == (0.86, 2.0, 0.8)


def test_compiler_reads_every_part():
    from copper_cli import compile_board, part

    imports = " ".join(f'import p{i} "github.com/andenore/CopperLib/packages/parts/{package}";'
                       for i, (package, _, _) in enumerate(CASES))
    components = " ".join(f"component X{i}: p{i}.{symbol};" for i, (_, symbol, _) in enumerate(CASES))
    design = compile_board(f"board Test {{ {imports} {components} }}")
    for i, (package, symbol, _) in enumerate(CASES):
        compiled = part(design, f"p{i}.{symbol}")
        assert {name: pin["number"] for name, pin in compiled["pins"].items()} == dict(_pins(package))
        assert not compiled["internal_pad_groups"]
