"""Infineon EZ-USB FX3 CYUSB3014-BZXC: ball map, footprint and supply counts against the recorded datasheet evidence."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from copper_cli import audit_footprints, compile_board, part

PACKAGE = Path(__file__).resolve().parents[1] / "packages/parts/infineon/cyusb3014"
BOARD = ('board T { import fx3 "github.com/andenore/CopperLib/packages/parts/infineon/cyusb3014"; '
         'component U: fx3.CYUSB3014_BZXC; }')
GRID = {f"{row}{column}" for row in "ABCDEFGHJKL" for column in range(1, 12)}
CONTRACT = json.loads((PACKAGE / "evidence/contract.json").read_text(encoding="utf-8"))["CYUSB3014_BZXC"]
BALLS = json.loads((PACKAGE / "evidence/ball-table.json").read_text(encoding="utf-8"))["balls"]


def fx3():
    return part(compile_board(BOARD), "fx3.CYUSB3014_BZXC")


def group(name: str) -> str:
    return re.sub(r"_[A-L]\d+$", "", name)


def test_121_unique_balls_cover_the_11x11_grid_with_unique_names():
    item = fx3()
    numbers = [pin["number"] for pin in item["pins"].values()]
    assert len(numbers) == 121 and set(numbers) == GRID
    # part() keys pins by name: 121 keys means no name is repeated.
    assert len(item["pins"]) == 121


def test_pin_map_is_the_recorded_datasheet_ball_table():
    assert {pin["number"]: name for name, pin in fx3()["pins"].items()} == {row["ball"]: row["pin"] for row in BALLS}
    # Table 7 and Figure 6 of 001-52136 *Z agree on every ball but D11.
    disagree = [row["ball"] for row in BALLS
                if row["figure6_name"].upper() != row["datasheet_name"].upper().split("/")[0]]
    assert disagree == ["D11"]


def test_footprint_pads_equal_part_pins():
    report = audit_footprints(BOARD)
    assert report["entries"][0]["passed"] and not report["entries"][0]["errors"]
    land = PACKAGE / CONTRACT["footprint"]
    assert hashlib.sha256(land.read_bytes()).hexdigest() == CONTRACT["footprint_sha256"]
    pads = {name: (float(x), float(y), float(size)) for name, x, y, size in re.findall(
        r'\(pad "(\w+)" smd circle \(at (\S+) (\S+)\) \(size (\S+) \S+\)', land.read_text(encoding="utf-8"))}
    assert set(pads) == {pin["number"] for pin in fx3()["pins"].values()}
    # Figure 30: 0.8 mm pitch, 8.0 mm ball matrix, A1 top left; AN70707 section 11: 11 mil land.
    for ball, (x, y, size) in pads.items():
        assert size == 0.28
        assert round(x, 3) == round(-4 + 0.8 * (int(ball[1:]) - 1), 3)
        assert round(y, 3) == round(-4 + 0.8 * "ABCDEFGHJKL".index(ball[0]), 3)


def test_supply_and_ground_counts_match_the_datasheet():
    pins = fx3()["pins"]
    domains = lambda name: (pins[name]["profile"] or {}).get("domains", [])
    power = Counter(group(name) for name in pins if domains(name) == ["power"])
    ground = Counter(group(name) for name in pins if domains(name) == ["ground"])
    counts = CONTRACT["counts"]
    assert power == {name: counts[name] for name in ("VDD", "AVDD", "U3TXVDDQ", "U3RXVDDQ", "VIO1", "VIO2", "VIO3",
                                                      "VIO4", "VIO5", "CVDDQ", "VBATT", "VBUS")}
    assert ground == {"VSS": 14, "AVSS": 1, "U3VSSQ": 1}
    assert sum(power.values()) == counts["supply_balls"] == 20 and sum(ground.values()) == counts["ground_balls"] == 16
    assert sum(1 for name in pins if re.match(r"GPIO\d+", name)) == 58


def test_supply_limits_and_connection_policies():
    pins = fx3()["pins"]
    limits = lambda name: tuple(float(pins[name]["profile"]["voltage"][bound]["value"]) for bound in ("minimum", "maximum"))
    for name in ("VDD_B10", "AVDD", "U3TXVDDQ", "U3RXVDDQ"):
        assert limits(name) == (1.15, 1.25)
    for name in ("VIO1_H11", "VIO1_L9", "VIO2", "VIO3", "VIO4", "CVDDQ"):
        assert limits(name) == (1.7, 3.6)
    assert limits("VIO5") == (1.15, 3.6) and limits("VBATT") == (3.2, 6.0) and limits("VBUS") == (4.0, 6.0)
    policy = lambda name: pins[name]["connection_policy"]
    # Straps, reset, USB and the reference resistors are never optional.
    for name in ("GPIO30_PMODE0", "GPIO31_PMODE1", "GPIO32_PMODE2", "FSLC0", "FSLC1", "FSLC2", "RESET_N",
                 "SSRXP", "SSRXM", "SSTXP", "SSTXM", "DP", "DM", "R_USB2", "R_USB3", "VBUS"):
        assert policy(name) == "normal"
    for name in ("XTALIN", "XTALOUT", "CLKIN", "CLKIN_32", "OTG_ID", "INT_N_CTL15", "TDI", "TDO", "TMS", "TCK",
                 "TRST_N", "VBATT", "GPIO0_DQ0", "GPIO16_PCLK", "GPIO49_DQ31", "GPIO53_SPI_SCK"):
        assert policy(name) == "optional"
    assert policy("NC_A11") == "do_not_connect" and pins["NC_A11"]["profile"] is None
    # D11 is O[60] in Table 7 and NC in Figure 6: kept as an unmodeled pad.
    assert policy("O60_D11") == "optional" and pins["O60_D11"]["profile"] is None
    assert all(policy(name) == "required" for name in pins
               if group(name) in ("VDD", "VSS", "AVDD", "AVSS", "U3VSSQ", "U3TXVDDQ", "U3RXVDDQ", "VIO1", "CVDDQ"))


def test_gpif_and_boot_roles_sit_on_the_datasheet_balls():
    pins = fx3()["pins"]
    number = lambda name: pins[name]["number"]
    assert (number("GPIO0_DQ0"), number("GPIO15_DQ15"), number("GPIO16_PCLK")) == ("F10", "G8", "J6")
    assert (number("GPIO33_DQ16"), number("GPIO44_DQ27"), number("GPIO46_DQ28"), number("GPIO49_DQ31")) == ("K2", "F3", "F5", "E4")
    assert (number("GPIO17_CTL0"), number("GPIO29_CTL12"), number("INT_N_CTL15")) == ("K8", "H5", "L8")
    assert (number("GPIO30_PMODE0"), number("GPIO31_PMODE1"), number("GPIO32_PMODE2")) == ("G4", "H4", "L4")
    assert (number("GPIO53_SPI_SCK"), number("GPIO54_SPI_SSN"), number("GPIO55_SPI_MISO"), number("GPIO56_SPI_MOSI")) == ("D4", "C1", "C2", "D5")
    assert (number("SSRXM"), number("SSRXP"), number("SSTXP"), number("SSTXM"), number("DP"), number("DM")) == ("A3", "A4", "A5", "A6", "A9", "A10")
    assert (number("R_USB3"), number("R_USB2"), number("VBUS"), number("VBATT"), number("OTG_ID")) == ("B3", "C8", "E11", "E10", "C9")
    assert (number("FSLC0"), number("FSLC1"), number("FSLC2"), number("CLKIN"), number("RESET_N")) == ("B2", "B4", "E6", "D7", "C5")
    assert pins["GPIO0_DQ0"]["profile"]["io_supply"] == "VIO1_H11" and pins["GPIO33_DQ16"]["profile"]["io_supply"] == "VIO2"
    assert pins["GPIO46_DQ28"]["profile"]["io_supply"] == "VIO3" and pins["GPIO53_SPI_SCK"]["profile"]["io_supply"] == "VIO4"
    assert pins["CLKIN"]["profile"]["io_supply"] == "CVDDQ" and pins["TCK"]["profile"]["io_supply"] == "VIO5"
