from dataclasses import dataclass

import pytest

from tests.conftest import Device, StubProc
from tests.zcl_consts import (
    ZCL_ATTR_MULTISTATE_INPUT_NUMBER_OF_STATES,
    ZCL_ATTR_MULTISTATE_INPUT_PRESENT_VALUE,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_ACTIONS,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_BINDING_MODE,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LEVEL_MOVE_RATE,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_DUR,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_MODE,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_INDEX,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_MODE,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TYPE,
    ZCL_CLUSTER_MULTISTATE_INPUT_BASIC,
    ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
    ZCL_ONOFF_CONFIGURATION_BINDED_MODE_SHORT,
    ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL,
    ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT,
    ZCL_ONOFF_CONFIGURATION_RELAY_MODE_SHORT,
    ZCL_ONOFF_CONFIGURATION_SCENE_DISABLED,
    ZCL_ONOFF_CONFIGURATION_SWITCH_ACTION_TOGGLE_SIMPLE,
    ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_TOGGLE,
)


@dataclass
class AttrValueTestCase:
    name: str
    cluster: int
    attr: int
    expected: str


ATTR_TEST_CASES = [
    AttrValueTestCase(
        name="Switch Type",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TYPE,
        expected=str(ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_TOGGLE),
    ),
    AttrValueTestCase(
        name="Switch Actions",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_ACTIONS,
        expected=str(ZCL_ONOFF_CONFIGURATION_SWITCH_ACTION_TOGGLE_SIMPLE),
    ),
    AttrValueTestCase(
        name="Switch Mode",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_MODE,
        expected=str(ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_TOGGLE),
    ),
    AttrValueTestCase(
        name="Relay Mode",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_MODE,
        expected=str(ZCL_ONOFF_CONFIGURATION_RELAY_MODE_SHORT),
    ),
    AttrValueTestCase(
        name="Long Press Duration",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_DUR,
        expected="800",
    ),
    AttrValueTestCase(
        name="Level Move Rate",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LEVEL_MOVE_RATE,
        expected="50",
    ),
    AttrValueTestCase(
        name="Binding Mode",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_BINDING_MODE,
        expected=str(ZCL_ONOFF_CONFIGURATION_BINDED_MODE_SHORT),
    ),
    AttrValueTestCase(
        name="Scene Group ID",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID,
        expected="0",
    ),
    AttrValueTestCase(
        name="Double Press Scene ID",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID,
        expected=str(ZCL_ONOFF_CONFIGURATION_SCENE_DISABLED),
    ),
    AttrValueTestCase(
        name="Triple Press Scene ID",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID,
        expected=str(ZCL_ONOFF_CONFIGURATION_SCENE_DISABLED),
    ),
    AttrValueTestCase(
        name="Long Press Action",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT,
        expected=str(ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL),
    ),
    AttrValueTestCase(
        name="Report Multi Press",
        cluster=ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        attr=ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS,
        expected="0",
    ),
    AttrValueTestCase(
        name="Multistate Number of States",
        cluster=ZCL_CLUSTER_MULTISTATE_INPUT_BASIC,
        attr=ZCL_ATTR_MULTISTATE_INPUT_NUMBER_OF_STATES,
        expected="7",
    ),
    AttrValueTestCase(
        name="Multistate Present Value",
        cluster=ZCL_CLUSTER_MULTISTATE_INPUT_BASIC,
        attr=ZCL_ATTR_MULTISTATE_INPUT_PRESENT_VALUE,
        expected="0",
    ),
]


@pytest.mark.parametrize("case", ATTR_TEST_CASES, ids=lambda case: case.name)
def test_switch_cluster_read_attrs(
    device: Device, button_pins: list[str], case: AttrValueTestCase
):
    for endpoint, _ in enumerate(button_pins, start=1):
        assert (
            device.read_zigbee_attr(endpoint, case.cluster, case.attr) == case.expected
        )


def test_switch_cluster_read_relay_index(device: Device, button_pins: list[str]):
    for endpoint, _ in enumerate(button_pins, start=1):
        expected = str(endpoint)
        assert (
            device.read_zigbee_attr(
                endpoint,
                ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
                ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_INDEX,
            )
            == expected
        )


def test_switch_cluster_attributes_preserved_via_nvm() -> None:
    """Test that writable switch cluster attributes are preserved across device restarts via NVM"""
    device_config = "A;B;SA0u;SA1u;RB0;RB1;"  # Two switches and two relays
    endpoint = 1

    test_values = {
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_ACTIONS: "2",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_MODE: "1",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_MODE: "1",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_RELAY_INDEX: "2",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_DUR: "900",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LEVEL_MOVE_RATE: "100",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_BINDING_MODE: "1",
        # Scene config, stored in a separate NV item
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID: "3951",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID: "1",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID: "2",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT: str(
            ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT
        ),
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS: "1",
    }

    # First session: write all test values
    with StubProc(device_config=device_config) as proc:
        device = Device(proc)

        for attr_id, value in test_values.items():
            device.write_zigbee_attr(
                endpoint, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, attr_id, value
            )
    # Second session: restart device and verify values are preserved
    with StubProc(device_config=device_config) as proc:
        device = Device(proc)

        for attr_id, expected_value in test_values.items():
            actual_value = device.read_zigbee_attr(
                endpoint, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, attr_id
            )
            assert actual_value == expected_value, (
                f"Attribute {attr_id:04x} not preserved via NVM: expected {expected_value}, got {actual_value}"
            )


SCENE_CONFIG_DEFAULTS = {
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID: "0",
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID: str(
        ZCL_ONOFF_CONFIGURATION_SCENE_DISABLED
    ),
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID: str(
        ZCL_ONOFF_CONFIGURATION_SCENE_DISABLED
    ),
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT: str(
        ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL
    ),
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS: "0",
}


def read_scene_config(device: Device, endpoint: int) -> dict[int, str]:
    return {
        attr: device.read_zigbee_attr(endpoint, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, attr)
        for attr in SCENE_CONFIG_DEFAULTS
    }


def test_switch_scene_config_is_per_switch() -> None:
    """Scene config written on one switch leaves the other switch at defaults."""
    device_config = "A;B;SA0u;SA1u;RB0;RB1;"
    values = {
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID: "3951",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID: "1",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID: "2",
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT: str(
            ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT
        ),
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS: "1",
    }

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        for attr, value in values.items():
            device.write_zigbee_attr(2, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, attr, value)
        assert read_scene_config(device, 1) == SCENE_CONFIG_DEFAULTS
        assert read_scene_config(device, 2) == values

    # After a restart, each switch loads its own NV item
    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        assert read_scene_config(device, 1) == SCENE_CONFIG_DEFAULTS
        assert read_scene_config(device, 2) == values


def test_switch_scene_config_does_not_reset_switch_config() -> None:
    """Writing the scene config keeps the switch config in its own NV item."""
    device_config = "A;B;SA0u;RB0;"

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        device.write_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LEVEL_MOVE_RATE, 100,
        )
        device.write_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID, 7,
        )
        # Written after the scene config, so it must not overwrite it
        device.write_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_BINDING_MODE, 1,
        )

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        read = lambda attr: device.read_zigbee_attr(  # noqa: E731
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, attr
        )
        assert read(ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LEVEL_MOVE_RATE) == "100"
        assert read(ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID) == "7"
        assert read(ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_BINDING_MODE) == "1"


@pytest.mark.parametrize("value", [2, 0xFE])
def test_long_press_action_invalid_value_falls_back_to_level(value: int) -> None:
    device_config = "A;B;SA0u;RB0;"
    level = str(ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL)

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        device.write_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT, value,
        )
        assert device.read_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT,
        ) == level

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        assert device.read_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT,
        ) == level


def test_report_multi_press_normalized_to_boolean() -> None:
    """Any non-zero value enables the flag; it reads back and persists as 1."""
    device_config = "A;B;SA0u;RB0;"

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        device.write_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS, 2,
        )
        assert device.read_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS,
        ) == "1"

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        assert device.read_zigbee_attr(
            1, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
            ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS,
        ) == "1"
