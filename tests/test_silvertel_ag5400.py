import json
import re
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1] / "packages/parts/silvertel/ag5400"


def test_ag5405_pins_match_evidence_and_footprint():
    source = (PACKAGE / "part.copper").read_text(encoding="utf-8")
    evidence = json.loads((PACKAGE / "evidence/source.json").read_text(encoding="utf-8"))
    footprint = (PACKAGE / "footprints/Ag5400_SIL.kicad_mod").read_text(encoding="utf-8")

    pins = dict(re.findall(r'pin (\w+) \{ number = "(\d+)"', source))
    assert {int(number): name for name, number in pins.items()} == {
        number: name for number, name, _, _ in evidence["pins"]
    }
    pads = {
        int(number): float(x)
        for number, x in re.findall(r'\(pad "(\d+)" thru_hole \w+ \(at ([\d.]+) 0\)', footprint)
    }
    assert sorted(pads) == list(range(1, 11))
    assert [pads[n] for n in range(1, 11)] == evidence["pin_positions_mm_from_pin1"]
    assert footprint.count("(drill 1.1)") == 10


def test_ag5405_isolation_barrier_lies_between_the_pin_groups():
    evidence = json.loads((PACKAGE / "evidence/source.json").read_text(encoding="utf-8"))
    footprint = (PACKAGE / "footprints/Ag5400_SIL.kicad_mod").read_text(encoding="utf-8")
    start, end = evidence["isolation_barrier_mm_from_pin1"]
    positions = evidence["pin_positions_mm_from_pin1"]
    assert positions[5] + 0.95 < start < end < positions[6] - 0.95
    assert f"(xy {start} -10.5) (xy {end} -10.5)" in footprint
    assert "copperpour not_allowed" in footprint
