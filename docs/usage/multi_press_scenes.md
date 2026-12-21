# Multi-Press Scene Recall

> Read this document if you want a double or triple press of a push button to recall a scene in a group of lights, directly via Zigbee binding and without a home automation system in the loop.

A switch endpoint can send **RecallScene** to its bound group on the 2nd and 3rd press within the multi-press window. The 1st press keeps its normal action without any delay, so a double press first toggles the lights and then recalls the scene.

The feature works for momentary (push button) switches only and is disabled by default. With the default configuration the device behaves exactly as before.

## How It Works

| Press (within 800 ms of the previous release) | Action to bindings | Relay (if coupled) | Press action reported |
|---|---|---|---|
| 1st | OnOff as configured (`switch_actions`) | as configured | `press` |
| 2nd, `double_press_scene_id` set | RecallScene(`scene_group_id`, `double_press_scene_id`) | unchanged | `double_press` |
| 3rd, `triple_press_scene_id` set | RecallScene(`scene_group_id`, `triple_press_scene_id`) | unchanged | `triple_press` |
| 2nd/3rd with the scene disabled (255), 4th and later | OnOff as configured | as configured | `press` |

- **When the scene is sent** follows `binded_mode`:
  - `rise` (press start): on press.
  - `short` (short press, default): on release, and only if the press was not a long press. Holding the 2nd press therefore sends no scene but a normal long press.
  - `long`: short presses send nothing to the bindings, so no scenes either.
- **Relay:** a press that recalls a scene leaves the relay alone, so a locally wired lamp doesn't flash on and off during a double press.
- **Long press** ends a sequence: the next press counts as the 1st again.
- **Toggle (rocker) switches** are not affected: every flip already is an action of its own.
- **Factory reset** by repeated presses keeps working; the scene presses count as presses.
- **Scenes store on/off:** recalling a scene stored while the lights were on turns them on, even if the 1st press turned them off.

## Configuration

Attributes of the `OnOffSwitchConfiguration` cluster (`0x0007`) on each switch endpoint. They are stored per switch and survive OTA updates.

| ID | Name | Type | Default | Description |
|---|---|---|---|---|
| `0xff06` | `scene_group_id` | uint16 | `0` | Group ID sent in RecallScene. Must be the group the Scenes cluster is bound to and the scenes are stored in. |
| `0xff07` | `double_press_scene_id` | uint8 | `255` | Scene recalled on a double press; `255` = disabled |
| `0xff08` | `triple_press_scene_id` | uint8 | `255` | Scene recalled on a triple press; `255` = disabled |
| `0xff09` | `long_press_action` | enum8 | `0` | `0` = level control (dim the bound devices, as before), `1` = report only (no LevelControl commands, the long press is only reported) |
| `0xff0a` | `report_multi_press` | bool | `0` | Report `double_press`/`triple_press` for every quick 2nd/3rd press, also without a configured scene (for automations). Off: only presses that recall a scene report them. |

### Press action values

The `MultistateInput` cluster (`0x0012`, attribute `present_value`) of each switch endpoint reports:

| Value | Name |
|---|---|
| 0 | `released` |
| 1 | `press` |
| 2 | `long_press` |
| 3 | `position_on` (toggle switches) |
| 4 | `position_off` (toggle switches) |
| 5 | `double_press` |
| 6 | `triple_press` |

Values 5 and 6 need an updated ZHA quirk or Z2M converter. Older ones don't know them.

## Setup with ZHA

The example uses switch endpoint 1, a ZHA group with ID `0x0F6F` (3951) and scenes 1 and 2. ZHA shows group IDs in hex; actions take them in decimal.

1. **Quirk:** use the ZHA quirk of this firmware version (`zha/switch_quirk.py`). It adds the configuration entities and the Scenes cluster.
2. **Switch mode:** set "Switch mode 1" to `Momentary`.
3. **Group:** create a ZHA group with the lights.
4. **Store the scenes in the lights.** Set the lights to the desired state (on), then in Developer Tools → Actions:

   ```yaml
   action: zha.issue_zigbee_group_command
   data:
     group: 3951
     cluster_id: 5
     cluster_type: in
     command: 4  # store_scene
     args: [3951, 1]  # group ID, scene ID
   ```

   Repeat with another state for scene 2. Check that it worked: `scene_count` (Scenes cluster, attribute `0x0000`) of a light must be at least 1. Group commands get no reply, so the action always reports success.
5. **Bind OnOff** of endpoint 1 to the group: device page → ⋮ → *Manage Zigbee device* → *Bindings* → group binding.
6. **Bind Scenes** of endpoint 1 to the group. ZHA's binding UI doesn't offer the Scenes cluster; use [ZHA Toolkit](https://github.com/mdeweerd/zha-toolkit):

   ```yaml
   action: zha_toolkit.bind_group
   data:
     ieee: <IEEE address of the switch>
     command_data: 3951  # group ID
     endpoint: 1
     cluster: 5  # Scenes
   ```

   `zha_toolkit.binds_get` with the same `ieee` lists the bindings (in the log or its event).
7. **Configuration entities** of switch 1: "Scene group ID 1" = 3951, "Double press scene ID 1" = 1, "Triple press scene ID 1" = 2. Optionally "Long press action 1" = `ReportOnly`, if the long press should only go to automations.

## Notes

- **Group ID mismatch:** if `scene_group_id` differs from the group the scenes are stored in, the lights ignore the command.
- **Timing:** the window is 800 ms from the release of one press to the start of the next.
- **Automations:** the 1st press is reported immediately as `press`. An automation for "single press only" has to wait whether a `double_press` follows.
