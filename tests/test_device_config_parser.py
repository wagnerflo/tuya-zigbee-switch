import re
from pathlib import Path

import pytest

from client import StubProc
from conftest import Device
from zcl_consts import (
    ZCL_ATTR_BASIC_MFR_NAME,
    ZCL_ATTR_COVER_SWITCH_SWITCH_TYPE,
    ZCL_ATTR_MULTISTATE_INPUT_PRESENT_VALUE,
    ZCL_ATTR_ONOFF,
    ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_MODE,
    ZCL_ATTR_WINDOW_COVERING_MOVING,
    ZCL_CLUSTER_BASIC,
    ZCL_CLUSTER_COVER_SWITCH_CONFIG,
    ZCL_CLUSTER_GROUPS,
    ZCL_CLUSTER_LEVEL_CONTROL,
    ZCL_CLUSTER_MULTISTATE_INPUT_BASIC,
    ZCL_CLUSTER_ON_OFF,
    ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
    ZCL_CLUSTER_OTA_BOOTLOAD,
    ZCL_CLUSTER_SCENES,
    ZCL_CLUSTER_WINDOW_COVERING,
)


@pytest.mark.parametrize(
    "device_config",
    [
        # Default test config: 36 clusters
        "StubManufacturer;StubDevice;LC0;SA0u;SA1u;SA2u;SA3u;RB0;RB1;RB2;RB3;CC0C1;CC2C3;",
        # 4 switches, 4 relays, cover switch, cover: 38 clusters, more than
        # the former fixed pool of 32
        "A;B;SA0u;SA1u;SA2u;SA3u;RB0;RB1;RB2;RB3;XC0C1u;CC2C3;",
    ],
    ids=["default_36_clusters", "38_clusters"],
)
def test_endpoints_layout_matches_config(device: Device, device_config: str):
    # smoke: basic cluster present on ep1
    # relying on zcl_list_attrs output via read interface
    # Count switch endpoints by switches in config
    parts = [p for p in device_config.split(";") if p]
    num_switches = sum(1 for p in parts[2:] if p.startswith("S"))
    num_relays = sum(1 for p in parts[2:] if p.startswith("R"))
    num_cover_switches = sum(1 for p in parts[2:] if p.startswith("X"))
    num_covers = sum(1 for p in parts[2:] if p.startswith("C"))

    # For each switch endpoint, check presence of clusters
    for ep in range(1, num_switches + 1):
        # Switch config cluster has attributes
        assert (
            device.read_zigbee_attr(
                ep,
                ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG,
                ZCL_ATTR_ONOFF_CONFIGURATION_SWITCH_MODE,
            )
            is not None
        )
        # Multistate input has present value
        assert device.read_zigbee_attr(
            ep,
            ZCL_CLUSTER_MULTISTATE_INPUT_BASIC,
            ZCL_ATTR_MULTISTATE_INPUT_PRESENT_VALUE,
        ) in ("0", "1", "2")

    # For each relay endpoint check ONOFF present
    relay_start = num_switches + 1
    for ep in range(relay_start, relay_start + num_relays):
        assert device.read_zigbee_attr(ep, ZCL_CLUSTER_ON_OFF, ZCL_ATTR_ONOFF) in (
            "0",
            "1",
        )

    # For each cover switch endpoint, check presence of clusters
    cover_switch_start = relay_start + num_relays
    for ep in range(cover_switch_start, cover_switch_start + num_cover_switches):
        # Cover switch config cluster has attributes
        assert (
            device.read_zigbee_attr(
                ep,
                ZCL_CLUSTER_COVER_SWITCH_CONFIG,
                ZCL_ATTR_COVER_SWITCH_SWITCH_TYPE,
            )
            is not None
        )
        # Multistate input has present value
        assert device.read_zigbee_attr(
            ep,
            ZCL_CLUSTER_MULTISTATE_INPUT_BASIC,
            ZCL_ATTR_MULTISTATE_INPUT_PRESENT_VALUE,
        ) in ("0", "1", "2")

    # For each cover endpoint check moving attribute present
    cover_start = cover_switch_start + num_cover_switches
    for ep in range(cover_start, cover_start + num_covers):
        assert device.read_zigbee_attr(
            ep,
            ZCL_CLUSTER_WINDOW_COVERING,
            ZCL_ATTR_WINDOW_COVERING_MOVING,
        ) in ("0", "1", "2")


@pytest.mark.parametrize(
    "cfg",
    [
        "Manu;Model;",  # minimal
        "X;Y;SA0u;LB1;RB2;",  # dedicated status LED + one switch/relay
        "X;Y;SA0u;IB0;RB1;",  # indicator LED for relays
        "X;Y;XA0A1u;CB0B1;",  # cover switch + cover
    ],
)
def test_various_configs_boot(cfg: str):
    p = StubProc(device_config=cfg).start()
    try:
        d = Device(p)
        _ = d.read_zigbee_attr(1, ZCL_CLUSTER_BASIC, ZCL_ATTR_BASIC_MFR_NAME)
    finally:
        p.stop()


# (cluster_id, is_server) added per endpoint type, in order
SWITCH_CLUSTERS = [
    (ZCL_CLUSTER_ON_OFF_SWITCH_CONFIG, True),
    (ZCL_CLUSTER_ON_OFF, False),
    (ZCL_CLUSTER_MULTISTATE_INPUT_BASIC, True),
    (ZCL_CLUSTER_LEVEL_CONTROL, False),
    (ZCL_CLUSTER_SCENES, False),
]
RELAY_CLUSTERS = [
    (ZCL_CLUSTER_ON_OFF, True),
    (ZCL_CLUSTER_LEVEL_CONTROL, True),
    (ZCL_CLUSTER_GROUPS, True),
]
COVER_SWITCH_CLUSTERS = [
    (ZCL_CLUSTER_COVER_SWITCH_CONFIG, True),
    (ZCL_CLUSTER_WINDOW_COVERING, False),
    (ZCL_CLUSTER_MULTISTATE_INPUT_BASIC, True),
]
COVER_CLUSTERS = [
    (ZCL_CLUSTER_WINDOW_COVERING, True),
]
EP1_FIXED_CLUSTERS = [
    (ZCL_CLUSTER_BASIC, True),
    (ZCL_CLUSTER_OTA_BOOTLOAD, False),
]


@pytest.mark.parametrize(
    "device_config",
    [
        # Default test config: 10 endpoints, 36 clusters
        "StubManufacturer;StubDevice;LC0;SA0u;SA1u;SA2u;SA3u;RB0;RB1;RB2;RB3;CC0C1;CC2C3;",
        # Every endpoint type: 38 clusters
        "A;B;SA0u;SA1u;SA2u;SA3u;RB0;RB1;RB2;RB3;XC0C1u;CC2C3;",
    ],
    ids=["default", "all_endpoint_types"],
)
def test_endpoint_cluster_lists(device: Device, device_config: str):
    """Every endpoint has exactly the clusters of its type, in order."""
    parts = [p for p in device_config.split(";") if p][2:]
    types = (
        [SWITCH_CLUSTERS] * sum(p.startswith("S") for p in parts)
        + [RELAY_CLUSTERS] * sum(p.startswith("R") for p in parts)
        + [COVER_SWITCH_CLUSTERS] * sum(p.startswith("X") for p in parts)
        + [COVER_CLUSTERS] * sum(p.startswith("C") for p in parts)
    )

    for ep, expected in enumerate(types, start=1):
        if ep == 1:
            expected = EP1_FIXED_CLUSTERS + expected
        assert device.list_clusters(ep) == expected, f"endpoint {ep}"


def test_scenes_client_only_on_switch_endpoints(device: Device, device_config: str):
    """Switch endpoints have a Scenes client cluster for binding; others don't."""
    parts = [p for p in device_config.split(";") if p][2:]
    num_switches = sum(p.startswith("S") for p in parts)
    num_endpoints = sum(p[0] in "SRXC" for p in parts)

    for ep in range(1, num_endpoints + 1):
        clusters = device.list_clusters(ep)
        if ep <= num_switches:
            assert (ZCL_CLUSTER_SCENES, False) in clusters, f"endpoint {ep}"
        else:
            assert all(c != ZCL_CLUSTER_SCENES for c, _ in clusters), f"endpoint {ep}"


CLUSTER_LIMITS_H = (
    Path(__file__).resolve().parent.parent / "src" / "device_config" / "cluster_limits.h"
)

END_DEVICE_CMD = ["./build/stub/stub_end_device"]


def read_cluster_limits() -> dict[str, int]:
    """Numeric #defines from cluster_limits.h, e.g. {"CLUSTERS_PER_SWITCH": 5}."""
    text = CLUSTER_LIMITS_H.read_text()
    return {
        m.group(1): int(m.group(2))
        for m in re.finditer(r"^#define\s+(\w+)\s+(\d+)\b", text, re.MULTILINE)
    }


def assert_limit(
    limits: dict[str, int], name: str, actual: int, what: str, unit: str = "clusters"
) -> None:
    assert limits[name] == actual, (
        f"{name} is {limits[name]}, but {what} has {actual} {unit}: "
        f"update src/device_config/cluster_limits.h"
    )


def test_cluster_limits_match_endpoints():
    """CLUSTERS_PER_* in cluster_limits.h match the clusters the firmware adds.

    The cluster pool is sized from these constants. If a cluster is added to
    an endpoint type without raising its constant, the pool can become too
    small without any other test noticing.
    """
    limits = read_cluster_limits()
    # ep1 switch (+ fixed clusters), ep2 switch, ep3 relay, ep4 cover switch,
    # ep5 cover
    with StubProc(device_config="A;B;SA0u;SA1u;RB0;XC0C1u;CC2C3;") as proc:
        device = Device(proc)
        assert_limit(limits, "CLUSTERS_PER_SWITCH", len(device.list_clusters(2)),
                     "a switch endpoint")
        assert_limit(limits, "CLUSTERS_PER_RELAY", len(device.list_clusters(3)),
                     "a relay endpoint")
        assert_limit(limits, "CLUSTERS_PER_COVER_SWITCH", len(device.list_clusters(4)),
                     "a cover switch endpoint")
        assert_limit(limits, "CLUSTERS_PER_COVER", len(device.list_clusters(5)),
                     "a cover endpoint")

    # Router without switches or relays: endpoint 1 has only the fixed
    # clusters (Basic, OTA), within CLUSTERS_FIXED
    with StubProc(device_config="A;B;") as proc:
        fixed = len(Device(proc).list_clusters(1))
        assert fixed <= limits["CLUSTERS_FIXED"], (
            f"CLUSTERS_FIXED is {limits['CLUSTERS_FIXED']}, but endpoint 1 of a "
            f"router has {fixed} fixed clusters: update "
            f"src/device_config/cluster_limits.h"
        )


def test_cluster_limits_fixed_on_battery_end_device():
    """Battery end device: Basic, OTA, PowerCfg and PollControl on endpoint 1."""
    limits = read_cluster_limits()
    # No switches or relays, so endpoint 1 has only the fixed clusters
    with StubProc(cmd=END_DEVICE_CMD, device_config="A;B;BTC5;") as proc:
        fixed = len(Device(proc).list_clusters(1))
        assert_limit(limits, "CLUSTERS_FIXED", fixed,
                     "endpoint 1 of a battery end device")


def test_attr_limits_match_endpoints():
    """ATTRS_PER_* in cluster_limits.h match the attributes the firmware adds.

    The Telink and Silabs attribute tables are sized from these constants and
    don't check bounds. The stub has no such table, so an overflow would go
    unnoticed in all other tests.
    """
    limits = read_cluster_limits()
    # ep1 switch (+ fixed clusters), ep2 switch, ep3 relay with indicator LED
    # (most attributes), ep4 cover switch, ep5 cover
    with StubProc(device_config="A;B;SA0u;SA1u;RB0;IB1;XC0C1u;CC2C3;") as proc:
        device = Device(proc)
        assert_limit(limits, "ATTRS_PER_SWITCH", device.count_attributes(2),
                     "a switch endpoint", "attributes")
        assert_limit(limits, "ATTRS_PER_RELAY", device.count_attributes(3),
                     "a relay endpoint with indicator LED", "attributes")
        assert_limit(limits, "ATTRS_PER_COVER_SWITCH", device.count_attributes(4),
                     "a cover switch endpoint", "attributes")
        assert_limit(limits, "ATTRS_PER_COVER", device.count_attributes(5),
                     "a cover endpoint", "attributes")

    # Router without switches or relays, with status LED (one more Basic
    # attribute): endpoint 1 has only the fixed clusters, within ATTRS_FIXED
    with StubProc(device_config="A;B;LC0;") as proc:
        fixed = Device(proc).count_attributes(1)
        assert fixed <= limits["ATTRS_FIXED"], (
            f"ATTRS_FIXED is {limits['ATTRS_FIXED']}, but endpoint 1 of a "
            f"router has {fixed} fixed attributes: update "
            f"src/device_config/cluster_limits.h"
        )


def test_attr_limits_fixed_on_battery_end_device():
    """Battery end device with status LED: Basic, OTA, PowerCfg, PollControl."""
    limits = read_cluster_limits()
    with StubProc(cmd=END_DEVICE_CMD, device_config="A;B;LC0;BTC5;") as proc:
        fixed = Device(proc).count_attributes(1)
        assert_limit(limits, "ATTRS_FIXED", fixed,
                     "endpoint 1 of a battery end device with status LED",
                     "attributes")
