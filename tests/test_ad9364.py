"""Analog Devices AD9364BBCZ: ball map, footprint and supply counts against the recorded data sheet evidence."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from copper_cli import audit_footprints, compile_board, part

PACKAGE = Path(__file__).resolve().parents[1] / "packages/parts/analog-devices/ad9364"
BOARD = ('board T { import trx "github.com/andenore/CopperLib/packages/parts/analog-devices/ad9364"; '
         'component U: trx.AD9364BBCZ; }')
ROWS = "ABCDEFGHJKLM"  # Figure 76: twelve rows, no I.
GRID = {f"{row}{column}" for row in ROWS for column in range(1, 13)}
CONTRACT = json.loads((PACKAGE / "evidence/contract.json").read_text(encoding="utf-8"))["AD9364BBCZ"]
BALLS = json.loads((PACKAGE / "evidence/ball-table.json").read_text(encoding="utf-8"))["balls"]


def trx():
    return part(compile_board(BOARD), "trx.AD9364BBCZ")


def group(name: str) -> str:
    """Strip the ball suffix that disambiguates a repeated Table 13 mnemonic."""
    return re.sub(r"_[A-M]\d+$", "", name)


def test_144_unique_balls_cover_the_12x12_grid_with_unique_names():
    item = trx()
    numbers = [pin["number"] for pin in item["pins"].values()]
    assert len(numbers) == 144 and set(numbers) == GRID
    assert not any(number.startswith("I") for number in numbers)
    # part() keys pins by name: 144 keys means no name is repeated.
    assert len(item["pins"]) == 144


def test_pin_map_is_the_recorded_table13_and_figure2():
    assert {pin["number"]: name for name, pin in trx()["pins"].items()} == {row["ball"]: row["pin"] for row in BALLS}
    assert len({row["ball"] for row in BALLS}) == 144
    for row in BALLS:
        assert row["datasheet_name"] == row["figure2_name"]
        assert group(row["pin"]) == row["datasheet_name"].replace("/", "_")
    assert Counter(row["type"] for row in BALLS) == CONTRACT["counts"]["table13_types"]
    assert Counter(row["figure2_class"] for row in BALLS) == {
        "ground": 43, "dc_power": 21, "analog_io": 19, "digital_io": 59, "no_connect": 2}


def test_footprint_pads_equal_part_pins_and_figure76():
    report = audit_footprints(BOARD)
    assert report["entries"][0]["passed"] and not report["entries"][0]["errors"]
    land = PACKAGE / CONTRACT["footprint"]
    assert hashlib.sha256(land.read_bytes()).hexdigest() == CONTRACT["footprint_sha256"]
    pads = {name: (float(x), float(y), float(size)) for name, x, y, size in re.findall(
        r'\(pad "(\w+)" smd circle \(at (\S+) (\S+)\) \(size (\S+) \S+\)', land.read_text(encoding="utf-8"))}
    assert len(pads) == 144 and set(pads) == {pin["number"] for pin in trx()["pins"].values()}
    # Figure 76: 0.80 mm pitch, 8.80 mm ball matrix, A1 top left (top view); UG-570 p119: 14 mil land.
    for ball, (x, y, size) in pads.items():
        assert size == 0.3556
        assert round(x, 3) == round(-4.4 + 0.8 * (int(ball[1:]) - 1), 3)
        assert round(y, 3) == round(-4.4 + 0.8 * ROWS.index(ball[0]), 3)


def test_supply_and_ground_counts_match_the_datasheet():
    pins = trx()["pins"]
    domains = lambda name: (pins[name]["profile"] or {}).get("domains", [])
    power = Counter(group(name) for name in pins if domains(name) == ["power"])
    ground = Counter(group(name) for name in pins if domains(name) == ["ground"])
    counts = CONTRACT["counts"]
    assert ground == {"VSSA": counts["VSSA"], "VSSD": counts["VSSD"]}
    assert sum(ground.values()) == counts["ground_balls"] == 43
    assert power == {name: counts[name] for name in power}
    assert sum(power.values()) == counts["figure2_dc_power_balls"] == 21
    assert sum(n for name, n in power.items() if name.startswith(("VDDA1P3", "VDDD1P3"))) == counts["supply_1p3_balls"] == 15
    assert sum(1 for name in pins if group(name) == "NC") == counts["no_connect_balls"] == 2


def test_supply_limits_and_connection_policies():
    pins = trx()["pins"]
    limits = lambda name: tuple(float(pins[name]["profile"]["voltage"][bound]["value"]) for bound in ("minimum", "maximum"))
    for name in pins:
        if group(name).startswith(("VDDA1P3", "VDDD1P3")):
            assert limits(name) == (1.267, 1.33), name
    assert limits("VDD_INTERFACE") == (1.14, 2.625)
    assert limits("VDD_GPO") == (1.235, 3.465)
    policy = lambda name: pins[name]["connection_policy"]
    # Optional only where Table 13 allows an open ball: XTALP with an external clock,
    # RX_FRAME_N and DATA_CLK_N in CMOS mode. A3 and M3 are NC.
    assert {name for name in pins if policy(name) == "optional"} == {"XTALP", "RX_FRAME_N", "DATA_CLK_N"}
    assert {name for name in pins if policy(name) == "do_not_connect"} == {"NC_A3", "NC_M3"}
    for name in pins:
        if group(name) in ("VSSA", "VSSD") or name.startswith(("VDD", "TX_VCO_LDO", "RX_VCO_LDO")):
            assert policy(name) == "required", name
    for name in ("RBIAS", "TEST_ENABLE", "RESETB"):
        assert policy(name) == "required"


def test_named_balls_sit_where_the_datasheet_puts_them():
    number = lambda name: trx()["pins"][name]["number"]
    assert (number("RXA_P"), number("RXA_N"), number("RXB_P"), number("RXB_N"), number("RXC_P"), number("RXC_N")) == \
        ("M1", "M2", "H1", "J1", "K1", "L1")
    assert (number("TXA_P"), number("TXA_N"), number("TXB_P"), number("TXB_N"), number("TX_MON")) == ("M7", "M8", "M9", "M10", "M5")
    assert (number("XTALP"), number("XTALN"), number("RBIAS"), number("AUXADC")) == ("M11", "M12", "L4", "L5")
    assert (number("TX_VCO_LDO_OUT"), number("VDDA1P1_TX_VCO"), number("RX_VCO_LDO_OUT"), number("VDDA1P1_RX_VCO")) == \
        ("B11", "A11", "G2", "G3")
    assert (number("DATA_CLK_P"), number("DATA_CLK_N"), number("FB_CLK_P"), number("FB_CLK_N")) == ("G11", "H11", "F10", "G10")
    assert (number("RX_FRAME_P"), number("RX_FRAME_N"), number("TX_FRAME_P"), number("TX_FRAME_N")) == ("G8", "G7", "G9", "H9")
    assert (number("P0_D0_TX_D0_N"), number("P0_D11_TX_D5_P"), number("P1_D0_RX_D0_N"), number("P1_D11_RX_D5_P")) == \
        ("E12", "E7", "K11", "H8")
    assert (number("CTRL_IN2"), number("CTRL_IN3"), number("CTRL_OUT4"), number("CTRL_OUT6")) == ("D6", "D5", "F6", "F4")
    assert (number("VDD_INTERFACE"), number("VDD_GPO"), number("VDDD1P3_DIG"), number("TEST_ENABLE")) == ("H12", "B8", "F12", "C4")
