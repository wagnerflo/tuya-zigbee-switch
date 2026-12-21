"""long_press_action: level control (default) or report only."""

import pytest

from tests.conftest import Device, RelayButtonPair
from tests.zcl_consts import (
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT,
    ZCL_CLUSTER_LEVEL_CONTROL,
    ZCL_CLUSTER_ON_OFF,
    ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
    ZCL_CMD_LEVEL_MOVE_WITH_ON_OFF,
    ZCL_CMD_LEVEL_STOP_WITH_ON_OFF,
    ZCL_CMD_ONOFF_TOGGLE,
    ZCL_LEVEL_MOVE_DOWN,
    ZCL_LEVEL_MOVE_UP,
    ZCL_ONOFF_CONFIGURATION_BINDED_MODE_LONG,
    ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL,
    ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT,
    ZCL_ONOFF_CONFIGURATION_RELAY_MODE_LONG,
    ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY,
)

HAL_ZIGBEE_NETWORK_NOT_JOINED = 0
HAL_ZIGBEE_NETWORK_JOINED = 1

LONG_PRESS_MS = 1_000  # longer than the default 800 ms

# Multistate present_value
RELEASED = "0"
LONG_PRESS = "2"


def set_long_press_action(device: Device, endpoint: int, action: int) -> None:
    device.write_zigbee_attr(
        endpoint,
        ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
        ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_LONG_PRESS_ACT,
        action,
    )


def level_cmds(device: Device, endpoint: int) -> list[int]:
    return [cmd.cmd for cmd in device.zcl_list_cmds(endpoint, ZCL_CLUSTER_LEVEL_CONTROL)]


def level_move_directions(device: Device, endpoint: int) -> list[int]:
    return [
        cmd.data[0]
        for cmd in device.zcl_list_cmds(endpoint, ZCL_CLUSTER_LEVEL_CONTROL)
        if cmd.cmd == ZCL_CMD_LEVEL_MOVE_WITH_ON_OFF
    ]


def long_press(device: Device, pair: RelayButtonPair) -> list[str]:
    """Long press; return the multistate value while held and after release."""
    device.press_button(pair.button_pin)
    device.step_time(LONG_PRESS_MS)
    held = device.zcl_switch_get_multistate_value(pair.switch_endpoint)
    device.release_button(pair.button_pin)
    device.step_time(100)
    return [held, device.zcl_switch_get_multistate_value(pair.switch_endpoint)]


@pytest.fixture()
def momentary_device(device: Device, relay_button_pair: RelayButtonPair) -> Device:
    device.zcl_switch_mode_set(
        relay_button_pair.switch_endpoint, ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY
    )
    device.clear_events()
    return device


def test_level_action_sends_move_and_stop(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint

    assert long_press(momentary_device, relay_button_pair) == [LONG_PRESS, RELEASED]
    assert level_cmds(momentary_device, ep) == [
        ZCL_CMD_LEVEL_MOVE_WITH_ON_OFF,
        ZCL_CMD_LEVEL_STOP_WITH_ON_OFF,
    ]


def test_report_action_sends_no_level_control(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)

    # The long press is still reported to HA
    assert long_press(momentary_device, relay_button_pair) == [LONG_PRESS, RELEASED]
    assert momentary_device.zcl_list_cmds(ep) == []


def test_report_action_keeps_binded_mode_long(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)
    momentary_device.zcl_switch_binding_mode_set(ep, ZCL_ONOFF_CONFIGURATION_BINDED_MODE_LONG)

    long_press(momentary_device, relay_button_pair)

    assert [cmd.cmd for cmd in momentary_device.zcl_list_cmds(ep, ZCL_CLUSTER_ON_OFF)] == [
        ZCL_CMD_ONOFF_TOGGLE
    ]
    assert level_cmds(momentary_device, ep) == []


def test_report_action_keeps_relay_mode_long(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)
    momentary_device.zcl_switch_relay_mode_set(ep, ZCL_ONOFF_CONFIGURATION_RELAY_MODE_LONG)

    long_press(momentary_device, relay_button_pair)

    assert momentary_device.zcl_relay_get(relay_button_pair.relay_endpoint) == "1"
    assert level_cmds(momentary_device, ep) == []


def test_stop_sent_when_switched_to_report_while_held(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint

    momentary_device.press_button(relay_button_pair.button_pin)
    momentary_device.step_time(LONG_PRESS_MS)
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)
    momentary_device.release_button(relay_button_pair.button_pin)
    momentary_device.step_time(100)

    # The move already sent must be stopped
    assert level_cmds(momentary_device, ep) == [
        ZCL_CMD_LEVEL_MOVE_WITH_ON_OFF,
        ZCL_CMD_LEVEL_STOP_WITH_ON_OFF,
    ]


def test_no_stop_when_switched_to_level_while_held(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)

    momentary_device.press_button(relay_button_pair.button_pin)
    momentary_device.step_time(LONG_PRESS_MS)
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL)
    momentary_device.release_button(relay_button_pair.button_pin)
    momentary_device.step_time(100)

    assert level_cmds(momentary_device, ep) == []


def test_no_stop_when_move_not_sent_while_not_joined(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint

    momentary_device.set_network(HAL_ZIGBEE_NETWORK_NOT_JOINED)
    momentary_device.press_button(relay_button_pair.button_pin)
    momentary_device.step_time(LONG_PRESS_MS)
    momentary_device.set_network(HAL_ZIGBEE_NETWORK_JOINED)
    momentary_device.release_button(relay_button_pair.button_pin)
    momentary_device.step_time(100)

    assert level_cmds(momentary_device, ep) == []


def test_report_action_keeps_level_direction(
    momentary_device: Device, relay_button_pair: RelayButtonPair
):
    ep = relay_button_pair.switch_endpoint

    long_press(momentary_device, relay_button_pair)
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)
    long_press(momentary_device, relay_button_pair)
    set_long_press_action(momentary_device, ep, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_LEVEL)
    long_press(momentary_device, relay_button_pair)

    # The report-only long press doesn't flip the direction
    assert level_move_directions(momentary_device, ep) == [ZCL_LEVEL_MOVE_UP, ZCL_LEVEL_MOVE_DOWN]


def test_long_press_action_is_per_switch(
    device: Device, relay_button_pairs: list[RelayButtonPair]
):
    first, second = relay_button_pairs[:2]
    for pair in (first, second):
        device.zcl_switch_mode_set(
            pair.switch_endpoint, ZCL_ONOFF_CONFIGURATION_SWITCH_TYPE_MOMENTARY
        )
    set_long_press_action(device, first.switch_endpoint, ZCL_ONOFF_CONFIGURATION_LONG_PRESS_ACTION_REPORT)
    device.clear_events()

    long_press(device, first)
    long_press(device, second)

    assert level_cmds(device, first.switch_endpoint) == []
    assert level_cmds(device, second.switch_endpoint) == [
        ZCL_CMD_LEVEL_MOVE_WITH_ON_OFF,
        ZCL_CMD_LEVEL_STOP_WITH_ON_OFF,
    ]
