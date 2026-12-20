"""Multi-press scene recall: double/triple press send RecallScene to bindings."""

import pytest

from tests.client import StubProc
from tests.conftest import Device, RelayButtonPair
from tests.zcl_consts import (
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID,
    ZCL_CLUSTER_ON_OFF,
    ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
    ZCL_CLUSTER_SCENES,
    ZCL_CMD_ONOFF_TOGGLE,
    ZCL_CMD_SCENES_RECALL,
    ZCL_ONOFF_CONFIGURATION_BINDED_MODE_LONG,
    ZCL_ONOFF_CONFIGURATION_BINDED_MODE_RISE,
    ZCL_ONOFF_CONFIGURATION_BINDED_MODE_SHORT,
    ZCL_ONOFF_CONFIGURATION_RELAY_MODE_RISE,
    ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY,
)

HAL_ZIGBEE_NETWORK_NOT_JOINED = 0
HAL_ZIGBEE_NETWORK_JOINED = 1

GROUP_ID = 0x0F6F
DOUBLE_SCENE = 1
TRIPLE_SCENE = 2
WINDOW_PAUSE_MS = 1_000  # longer than the 800 ms multi-press window
LONG_PRESS_MS = 1_000

# Multistate present_value
RELEASED = "0"
PRESS = "1"
LONG_PRESS = "2"
POSITION_ON = "3"
POSITION_OFF = "4"
DOUBLE_PRESS = "5"
TRIPLE_PRESS = "6"

BINDED_MODES = pytest.mark.parametrize(
    "binded_mode",
    [ZCL_ONOFF_CONFIGURATION_BINDED_MODE_RISE, ZCL_ONOFF_CONFIGURATION_BINDED_MODE_SHORT],
    ids=["rise", "short"],
)


def write_switch_attr(device: Device, endpoint: int, attr: int, value: int) -> None:
    device.write_zigbee_attr(endpoint, ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, attr, value)


def configure_scenes(
    device: Device,
    endpoint: int,
    double: int = DOUBLE_SCENE,
    triple: int = TRIPLE_SCENE,
) -> None:
    write_switch_attr(device, endpoint, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID, GROUP_ID)
    write_switch_attr(device, endpoint, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_DOUBLE_SCENE_ID, double)
    write_switch_attr(device, endpoint, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_TRIPLE_SCENE_ID, triple)


def recalled_scenes(device: Device, endpoint: int) -> list[int]:
    """Scene IDs of all RecallScene commands sent; checks the group ID."""
    scenes = []
    for cmd in device.zcl_list_cmds(endpoint, ZCL_CLUSTER_SCENES):
        assert cmd.cmd == ZCL_CMD_SCENES_RECALL
        assert len(cmd.data) == 3
        assert cmd.data[:2] == GROUP_ID.to_bytes(2, "little")
        scenes.append(cmd.data[2])
    return scenes


def onoff_cmds(device: Device, endpoint: int) -> list[int]:
    return [cmd.cmd for cmd in device.zcl_list_cmds(endpoint, ZCL_CLUSTER_ON_OFF)]


def click_series(device: Device, pair: RelayButtonPair, count: int) -> list[str]:
    """Click `count` times within the window; return the multistate value of each press."""
    values = []
    for _ in range(count):
        device.press_button(pair.button_pin)
        values.append(device.zcl_switch_get_multistate_value(pair.switch_endpoint))
        device.release_button(pair.button_pin)
        assert device.zcl_switch_get_multistate_value(pair.switch_endpoint) == RELEASED
    device.step_time(100)
    return values


@pytest.fixture()
def momentary_device(device: Device, relay_button_pair: RelayButtonPair) -> Device:
    device.zcl_switch_mode_set(
        relay_button_pair.switch_endpoint, ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY
    )
    device.clear_events()
    return device


@BINDED_MODES
def test_double_and_triple_press_recall_scenes(
    momentary_device: Device, relay_button_pair: RelayButtonPair, binded_mode: int
):
    ep = relay_button_pair.switch_endpoint
    momentary_device.zcl_switch_binding_mode_set(ep, binded_mode)
    configure_scenes(momentary_device, ep)

    values = click_series(momentary_device, relay_button_pair, 3)

    assert values == [PRESS, DOUBLE_PRESS, TRIPLE_PRESS]
    assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE, TRIPLE_SCENE]
    # Only press 1 sends OnOff
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE]
    # Only press 1 toggles the relay (relay mode SHORT)
    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "1"


@BINDED_MODES
def test_scene_sent_on_press_or_release(
    momentary_device: Device, relay_button_pair: RelayButtonPair, binded_mode: int
):
    ep = relay_button_pair.switch_endpoint
    momentary_device.zcl_switch_binding_mode_set(ep, binded_mode)
    configure_scenes(momentary_device, ep)

    momentary_device.click_button(relay_button_pair.button_pin)
    momentary_device.press_button(relay_button_pair.button_pin)
    momentary_device.step_time(100)
    on_press = recalled_scenes(momentary_device, ep)
    momentary_device.release_button(relay_button_pair.button_pin)
    momentary_device.step_time(100)

    if binded_mode == ZCL_ONOFF_CONFIGURATION_BINDED_MODE_RISE:
        assert on_press == [DOUBLE_SCENE]
    else:
        assert on_press == []
    assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE]


@BINDED_MODES
def test_scene_press_skips_relay_in_rise_relay_mode(
    momentary_device: Device, relay_button_pair: RelayButtonPair, binded_mode: int
):
    ep = relay_button_pair.switch_endpoint
    momentary_device.zcl_switch_binding_mode_set(ep, binded_mode)
    momentary_device.zcl_switch_relay_mode_set(ep, ZCL_ONOFF_CONFIGURATION_RELAY_MODE_RISE)
    configure_scenes(momentary_device, ep)

    click_series(momentary_device, relay_button_pair, 3)

    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "1"


def test_disabled_scenes_behave_as_before(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    # Group set, but both scenes stay disabled (0xFF)
    write_switch_attr(momentary_device, ep, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_SCENE_GROUP_ID, GROUP_ID)

    values = click_series(momentary_device, relay_button_pair, 3)

    assert values == [PRESS, PRESS, PRESS]
    assert recalled_scenes(momentary_device, ep) == []
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE] * 3
    # Toggled three times
    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "1"


def test_only_double_scene_configured(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    configure_scenes(momentary_device, ep, triple=0xFF)

    values = click_series(momentary_device, relay_button_pair, 3)

    assert values == [PRESS, DOUBLE_PRESS, PRESS]
    assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE]
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE] * 2
    # Toggled by press 1 and 3
    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "0"


def test_fourth_press_behaves_as_single_press(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    configure_scenes(momentary_device, ep)

    values = click_series(momentary_device, relay_button_pair, 4)

    assert values == [PRESS, DOUBLE_PRESS, TRIPLE_PRESS, PRESS]
    assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE, TRIPLE_SCENE]
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE] * 2


def test_pause_longer_than_window_starts_new_sequence(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    configure_scenes(momentary_device, ep)

    first = click_series(momentary_device, relay_button_pair, 1)
    momentary_device.step_time(WINDOW_PAUSE_MS)
    second = click_series(momentary_device, relay_button_pair, 2)

    assert first + second == [PRESS, PRESS, DOUBLE_PRESS]
    assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE]
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE] * 2


@BINDED_MODES
def test_press_after_long_press_counts_as_first(
    momentary_device: Device, relay_button_pair: RelayButtonPair, binded_mode: int
):
    ep = relay_button_pair.switch_endpoint
    momentary_device.zcl_switch_binding_mode_set(ep, binded_mode)
    configure_scenes(momentary_device, ep)

    momentary_device.long_click_button(relay_button_pair.button_pin, LONG_PRESS_MS)
    momentary_device.clear_events()
    # Within the window, but a long press ends the sequence
    values = click_series(momentary_device, relay_button_pair, 2)

    assert values == [PRESS, DOUBLE_PRESS]
    assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE]
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE]


@BINDED_MODES
def test_held_second_press(
    momentary_device: Device, relay_button_pair: RelayButtonPair, binded_mode: int
):
    """RISE recalls the scene on press-down, SHORT sends nothing for a long press."""
    ep = relay_button_pair.switch_endpoint
    momentary_device.zcl_switch_binding_mode_set(ep, binded_mode)
    configure_scenes(momentary_device, ep)

    momentary_device.click_button(relay_button_pair.button_pin)
    momentary_device.press_button(relay_button_pair.button_pin)
    momentary_device.step_time(LONG_PRESS_MS)
    assert momentary_device.zcl_switch_get_multistate_value(ep) == LONG_PRESS
    momentary_device.release_button(relay_button_pair.button_pin)
    momentary_device.step_time(100)

    if binded_mode == ZCL_ONOFF_CONFIGURATION_BINDED_MODE_RISE:
        assert recalled_scenes(momentary_device, ep) == [DOUBLE_SCENE]
    else:
        assert recalled_scenes(momentary_device, ep) == []
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE]


@pytest.mark.parametrize("report_multi_press", [0, 1])
def test_binded_mode_long_sends_no_scenes(
    momentary_device: Device, relay_button_pair: RelayButtonPair, report_multi_press: int
):
    ep = relay_button_pair.switch_endpoint
    momentary_device.zcl_switch_binding_mode_set(ep, ZCL_ONOFF_CONFIGURATION_BINDED_MODE_LONG)
    write_switch_attr(
        momentary_device, ep, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS,
        report_multi_press,
    )
    configure_scenes(momentary_device, ep)

    values = click_series(momentary_device, relay_button_pair, 3)

    if report_multi_press:
        assert values == [PRESS, DOUBLE_PRESS, TRIPLE_PRESS]
    else:
        assert values == [PRESS, PRESS, PRESS]
    assert recalled_scenes(momentary_device, ep) == []
    assert onoff_cmds(momentary_device, ep) == []
    # The relay (mode SHORT) still toggles on every press
    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "1"


def test_report_multi_press_without_scenes(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    write_switch_attr(momentary_device, ep, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS, 1)

    values = click_series(momentary_device, relay_button_pair, 4)

    assert values == [PRESS, DOUBLE_PRESS, TRIPLE_PRESS, PRESS]
    # No scene configured: every press acts as before
    assert recalled_scenes(momentary_device, ep) == []
    assert onoff_cmds(momentary_device, ep) == [ZCL_CMD_ONOFF_TOGGLE] * 4
    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "0"


def test_toggle_mode_sends_no_scenes(device: Device, relay_button_pair: RelayButtonPair):
    """Switch type toggle (the default) ignores the scene config."""
    ep = relay_button_pair.switch_endpoint
    configure_scenes(device, ep)
    write_switch_attr(device, ep, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS, 1)
    device.clear_events()

    values = []
    for _ in range(3):
        device.press_button(relay_button_pair.button_pin)
        values.append(device.zcl_switch_get_multistate_value(ep))
        device.release_button(relay_button_pair.button_pin)
        values.append(device.zcl_switch_get_multistate_value(ep))
    device.step_time(100)

    assert values == [POSITION_ON, POSITION_OFF] * 3
    assert recalled_scenes(device, ep) == []
    assert len(onoff_cmds(device, ep)) == 6


def test_no_scene_sent_when_not_joined(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    configure_scenes(momentary_device, ep)
    momentary_device.set_network(HAL_ZIGBEE_NETWORK_NOT_JOINED)
    momentary_device.clear_events()

    values = click_series(momentary_device, relay_button_pair, 3)

    assert values == [PRESS, DOUBLE_PRESS, TRIPLE_PRESS]
    assert momentary_device.zcl_list_cmds(ep) == []
    # The relay still follows press 1 only
    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "1"


def test_scene_config_is_per_switch(
    device: Device, relay_button_pairs: list[RelayButtonPair]
):
    first, second = relay_button_pairs[:2]
    for pair in (first, second):
        device.zcl_switch_mode_set(
            pair.switch_endpoint, ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY
        )
    configure_scenes(device, first.switch_endpoint)
    device.clear_events()

    second_values = click_series(device, second, 3)
    device.step_time(WINDOW_PAUSE_MS)
    first_values = click_series(device, first, 3)

    assert second_values == [PRESS, PRESS, PRESS]
    assert recalled_scenes(device, second.switch_endpoint) == []
    assert onoff_cmds(device, second.switch_endpoint) == [ZCL_CMD_ONOFF_TOGGLE] * 3
    assert first_values == [PRESS, DOUBLE_PRESS, TRIPLE_PRESS]
    assert recalled_scenes(device, first.switch_endpoint) == [DOUBLE_SCENE, TRIPLE_SCENE]


def test_factory_reset_still_after_ten_presses_with_scenes() -> None:
    with StubProc(device_config="A;B;SA0u;RB1;") as proc:
        device = Device(proc)
        device.zcl_switch_mode_set(1, ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY)
        configure_scenes(device, 1)
        assert device.status()["joined"] == str(HAL_ZIGBEE_NETWORK_JOINED)

        for _ in range(9):
            device.click_button("A0")
        assert device.status()["joined"] == str(HAL_ZIGBEE_NETWORK_JOINED)

        device.click_button("A0")
        assert device.status()["joined"] != str(HAL_ZIGBEE_NETWORK_JOINED)


def test_report_multi_press_survives_restart() -> None:
    device_config = "A;B;SA0u;RB1;"
    pair = RelayButtonPair(relay_pin="B1", button_pin="A0", switch_endpoint=1, relay_endpoint=2)

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        device.zcl_switch_mode_set(1, ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY)
        write_switch_attr(device, 1, ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_REPORT_MULTI_PRESS, 1)

    with StubProc(device_config=device_config) as proc:
        device = Device(proc)
        assert click_series(device, pair, 2) == [PRESS, DOUBLE_PRESS]

