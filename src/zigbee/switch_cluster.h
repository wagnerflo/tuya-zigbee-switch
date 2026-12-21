#ifndef _SWITCH_CLUSTER_H_
#define _SWITCH_CLUSTER_H_

#include "base_components/button.h"
#include "base_components/led.h"
#include "hal/zigbee.h"
#include <stdint.h>

typedef struct {
    uint8_t  mode;
    uint8_t  action;
    uint8_t  relay_mode;
    uint8_t  relay_index;
    uint16_t button_long_press_duration;
    uint8_t  level_move_rate;
    uint8_t  binded_mode;
} zigbee_switch_cluster_config;

// Stored in its own NV item, so zigbee_switch_cluster_config keeps its size
// and existing settings survive an OTA update. The size is final: changing it
// would reset these settings to defaults.
typedef struct {
    uint16_t scene_group_id;
    uint8_t  double_press_scene_id;
    uint8_t  triple_press_scene_id;
    uint8_t  long_press_action;
    uint8_t  options; // SWITCH_SCENE_OPTION_* flags, other bits reserved (0)
} zigbee_switch_scene_config;

// Report double/triple press to the Multistate cluster also for presses that
// send no scene
#define SWITCH_SCENE_OPTION_REPORT_MULTI_PRESS    0x01

typedef struct {
    uint8_t              switch_idx;
    uint8_t              endpoint;
    uint8_t              mode;
    uint8_t              action;
    uint8_t              relay_mode;
    uint8_t              relay_index;
    uint8_t              binded_mode;
    button_t *           button;
    uint16_t             scene_group_id;
    uint8_t              double_press_scene_id;
    uint8_t              triple_press_scene_id;
    uint8_t              long_press_action;
    uint8_t              report_multi_press;
    hal_zigbee_attribute attr_infos[13];
    uint16_t             multistate_state;
    hal_zigbee_attribute multistate_attr_infos[4];
    uint8_t              level_move_rate;
    uint8_t              level_move_direction;
    uint8_t              level_move_sent; // Move sent on long press, Stop due on release
    led_t *              indicator_led;
    // Multi-press state of the current press (momentary mode only)
    uint8_t              press_index;         // 1 = single, 2 = double, ...
    uint8_t              press_scene_id;      // scene to recall, or SCENE_DISABLED
    uint8_t              last_press_was_long; // next press starts a new sequence
} zigbee_switch_cluster;

void switch_cluster_add_to_endpoint(zigbee_switch_cluster *cluster,
                                    hal_zigbee_endpoint *endpoint);

void switch_cluster_callback_attr_write_trampoline(uint8_t endpoint,
                                                   uint16_t attribute_id);

void update_switch_clusters(void);

#endif
