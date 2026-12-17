"""Real CM5 carrier contacts are not a fabricated active device model."""
from decimal import Decimal
from pathlib import Path
import json
import subprocess
import sys

import pytest
from copper_cli import check, compile_board, part

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "packages/profiles/raspberry_pi/cm5"
DATA = json.loads((PACKAGE / "evidence/pinout.json").read_text())
MECHANICS = json.loads((PACKAGE / "evidence/mechanics.json").read_text())


def source():
    grounds = []
    for row in DATA["pins"]:
        if row["signal"] == "GND":
            ref = "J1" if row["cm5_pin"] <= 100 else "J2"
            grounds.append(f'{ref}.GND_{row["cm5_pin"]};')
    return '''board Carrier {
        import cm5 "github.com/andenore/CopperLib/packages/profiles/raspberry_pi/cm5";
        component J1: cm5.CM5_GPIO_SOCKET;
        component J2: cm5.CM5_HS_SOCKET;
        net GND { ''' + " ".join(grounds) + ''' }
        net V5 { J1.V5_77; J1.V5_79; J1.V5_81; J1.V5_83; J1.V5_85; J1.V5_87; }
        net V3V3 { J1.V3V3_84; J1.V3V3_86; J1.GPIO_VREF; }
        net VBAT { J1.VBAT; }
        supply GND { voltage = 0V; external = true; }
        supply V5 { voltage = 5V; external = true; }
        supply V3V3 { voltage = 3.3V; external = true; }
        supply VBAT { voltage = 3V; external = true; }
        mechanical { outline rectangle { width = 70mm; height = 70mm; }
            use cm5.CM5Mounting as cm { gpio = J1; high_speed = J2; } }
    }'''


def test_socket_pin_table_is_complete_and_local_numbered():
    assert check(source()) == []
    board = compile_board(source())
    j1, j2 = (part(board, f"cm5.{name}") for name in ("CM5_GPIO_SOCKET", "CM5_HS_SOCKET"))
    for socket in (j1, j2):
        assert {p["number"] for p in socket["pins"].values()} == {str(n) for n in range(1, 101)}
        assert not socket["internal_pad_groups"]
        assert socket["manufacturer"] == "Amphenol"
        assert socket["source"]["checksum"] == "sha256:" + DATA["source"]["sha256"]
        for pin in socket["pins"].values():
            assert pin["connection_policy"] != "do_not_connect"
            if "power" not in pin["profile"]["domains"]:
                assert pin["profile"]["directions"] == ["passive"]
    assert j1["pins"]["GPIO14"]["number"] == "55"
    assert j1["pins"]["GPIO15"]["number"] == "51"
    assert j1["pins"]["GPIO_VREF"]["connection_policy"] == "required"
    assert j2["pins"]["USB_N"]["number"] == "3"
    assert j2["pins"]["USB_P"]["number"] == "5"
    assert j2["pins"]["GND_107"]["number"] == "7"
    assert j2["pins"]["HDMI0_SCL"]["number"] == "100"


def test_cm5_specific_contacts_come_from_the_cm5_table():
    board = compile_board(source())
    j1, j2 = (part(board, f"cm5.{name}") for name in ("CM5_GPIO_SOCKET", "CM5_HS_SOCKET"))
    expected_gpio = {"Fan_Tacho": 16, "Fan_PWM": 19, "LED_nACT": 21, "VBAT": 76, "PWR_Button": 92,
                     "nRPIBOOT": 93, "CC1": 94, "LED_nPWR": 95, "CC2": 96, "CAM_GPIO0": 97,
                     "PMIC_Enable": 99, "CAM_GPIO1": 100}
    expected_hs = {"PCIE_nWAKE": 104, "PCIE_PWR_EN": 106, "VBUS_EN": 111, "PCIe_CLK_nREQ": 102,
                   "MIPI0_D0_N": 115, "USB3_0_RX_N": 128, "USB3_0_RX_P": 130, "USB3_0_DP": 134,
                   "USB3_0_DM": 136, "USB3_0_TX_N": 140, "USB3_0_TX_P": 142, "USB3_1_RX_N": 157,
                   "USB3_1_DP": 163, "USB3_1_DM": 165, "USB3_1_TX_P": 171, "MIPI1_D3_P": 196}
    for name, number in expected_gpio.items():
        assert j1["pins"][name]["number"] == str(number)
    for name, number in expected_hs.items():
        assert j2["pins"][name]["number"] == str(number - 100)
    # CM4-only names must not leak into the CM5 sockets.
    for stale in ("Ethernet_nLED1", "Ethernet_SYNC_IN", "RUN_PG", "AnalogIP0", "AnalogIP1",
                  "GLOBAL_EN", "nEXTRST", "RESERVED_76"):
        assert stale not in j1["pins"]
    for stale in ("VDAC_COMP", "RESERVED_104", "RESERVED_106", "CAM0_D0_N", "DSI0_D0_N", "CAM1_D0_N"):
        assert stale not in j2["pins"]
    assert all(row["signal"] != "Reserved" for row in DATA["pins"])
    assert sum(row["signal"] == "GND" for row in DATA["pins"]) == 51


@pytest.mark.parametrize("edit,code", [
    (lambda t: t.replace("J2.GND_107;", ""), "REQUIRED_PIN_UNCONNECTED"),
    (lambda t: t.replace("J1.V5_87;", ""), "REQUIRED_PIN_UNCONNECTED"),
    (lambda t: t.replace("J1.GPIO_VREF;", ""), "REQUIRED_PIN_UNCONNECTED"),
    (lambda t: t.replace("voltage = 5V", "voltage = 5.5V"), "SUPPLY_VOLTAGE_HIGH"),
    (lambda t: t.replace("voltage = 5V", "voltage = 4.5V"), "SUPPLY_VOLTAGE_LOW"),
    (lambda t: t.replace("voltage = 3V", "voltage = 3.6V"), "SUPPLY_VOLTAGE_HIGH"),
])
def test_required_contacts_and_supply_limits_are_not_silently_waived(edit, code):
    assert code in {d["code"] for d in check(edit(source()))}


def test_profile_fragment_has_two_explicit_bindings_and_four_holes():
    mechanical = compile_board(source())["mechanical"]
    # The board owns the outline; the mounting profile contributes none.
    assert not any(feature["kind"] == "outline" and feature["instance"] == "cm"
                   for feature in mechanical["provenance"]["features"])
    assert len(mechanical["connectors"]) == 2
    assert len(mechanical["holes"]) == 4
    assert all(h["diameter_nm"] == 2700000 for h in mechanical["holes"])
    assert {(c["reference"], c["anchor_pad"]) for c in mechanical["connectors"]} == {("J1", "1"), ("J2", "1")}
    assert len(mechanical["keepouts"]) == 5
    assert all(k["maximum_height_nm"] is None for k in mechanical["keepouts"])


def test_profile_matches_recorded_mechanics():
    mechanical = compile_board(source())["mechanical"]
    anchors = {c["reference"]: (c["position"]["x_nm"], c["position"]["y_nm"]) for c in mechanical["connectors"]}
    expected = {ref: tuple(round(Decimal(str(v)) * 1000000) for v in MECHANICS[key])
                for ref, key in (("J1", "socket_1_pad_1_mm"), ("J2", "socket_2_pad_1_mm"))}
    assert anchors == expected
    # Datasheet Fig. 4: socket centrelines 3 mm inside the long module edges, 34 mm apart.
    assert anchors["J2"][0] - anchors["J1"][0] == 34000000
    assert anchors["J1"][0] + 1540000 == 10000000 + 3000000
    assert sorted((h["position"]["x_nm"], h["position"]["y_nm"]) for h in mechanical["holes"]) == sorted(
        (round(x * 1000000), round(y * 1000000)) for x, y in MECHANICS["mounting_holes_mm"])


def test_cm5_generator_is_current():
    subprocess.run([sys.executable, str(PACKAGE / "generate.py"), "--check"], check=True)


def test_receptacle_evidence_names_the_datasheet_part():
    maker = MECHANICS["manufacturer"]
    assert maker["mpn"] == "10164227-1001A1RLF"
    assert maker["mpn"] in MECHANICS["datasheet_stacking_variants"]["1.5 mm"]["mpn"]
    assert maker["maximum_current_per_contact_A"] == 0.3
    assert maker["mated_height_mm"] == MECHANICS["mating_height_mm"] == 1.5
    for name in ("gpio_socket.copper", "high_speed_socket.copper"):
        text = (PACKAGE / name).read_text(encoding="utf-8")
        assert "MPN: Amphenol 10164227-1001A1RLF" in text


def test_cm5_footprint_is_the_reviewed_cm4_land_pattern():
    relative = "footprints/Connector_Hirose_DF40.pretty/Hirose_DF40C-100DS-0.4V_2x50_P0.4mm.kicad_mod"
    assert (PACKAGE / relative).read_bytes() == (PACKAGE.parent / "cm4" / relative).read_bytes()


def test_rotated_mounting_is_a_rigid_transform_with_unchanged_contact_identity():
    original=compile_board(source())['mechanical']
    rotated=compile_board(source().replace('cm5.CM5Mounting as','cm5.CM5Mounting180 as'))['mechanical']
    assert len(original['connectors'])==len(rotated['connectors'])==2
    for a,b in zip(original['connectors'],rotated['connectors']):
        assert (a['reference'],a['anchor_pad'],a['footprint'],a['side'])==(b['reference'],b['anchor_pad'],b['footprint'],b['side'])
        assert a['position']['x_nm']+b['position']['x_nm']==60000000
        assert a['position']['y_nm']+b['position']['y_nm']==75000000
        assert (Decimal(a['rotation'])+180)%360==Decimal(b['rotation'])
    assert len(original['holes'])==len(rotated['holes'])==4
    for a,b in zip(original['holes'],rotated['holes']):
        assert a['position']['x_nm']+b['position']['x_nm']==60000000
        assert a['position']['y_nm']+b['position']['y_nm']==75000000
        assert a['diameter_nm']==b['diameter_nm']
    assert len(original['keepouts'])==len(rotated['keepouts'])==5
