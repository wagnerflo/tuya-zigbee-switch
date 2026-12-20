#ifndef _CLUSTER_LIMITS_H_
#define _CLUSTER_LIMITS_H_

// maximum number of Zigbee endpoints; endpoint numbers are 1..MAX_ZIGBEE_ENDPOINTS
#define MAX_ZIGBEE_ENDPOINTS         10

// size of lookup tables indexed by endpoint number (1-based, index 0 unused)
#define ENDPOINT_LOOKUP_SIZE         (MAX_ZIGBEE_ENDPOINTS + 1)

// maximum number of each cluster type a device config can define
#define MAX_SWITCH_CLUSTERS          4
#define MAX_RELAY_CLUSTERS           4
#define MAX_COVER_SWITCH_CLUSTERS    3
#define MAX_COVER_CLUSTERS           3

// number of hal_zigbee_cluster entries each *_add_to_endpoint() adds
#define CLUSTERS_PER_SWITCH          5 // OnOffSwitchConfig
                                       // OnOff client
                                       // MultistateInput
                                       // Level client
                                       // Scenes client
#define CLUSTERS_PER_RELAY           3 // OnOff
                                       // Level
                                       // Groups
#define CLUSTERS_PER_COVER_SWITCH    3
#define CLUSTERS_PER_COVER           1
#define CLUSTERS_FIXED               4 // Basic
                                       // OTA
                                       // PowerCfg (battery)
                                       // PollControl (end device)

// size of the cluster pool shared by all endpoints
#define MAX_CLUSTERS_TOTAL                                         \
        (CLUSTERS_FIXED                                            \
         + MAX_SWITCH_CLUSTERS * CLUSTERS_PER_SWITCH               \
         + MAX_RELAY_CLUSTERS * CLUSTERS_PER_RELAY                 \
         + MAX_COVER_SWITCH_CLUSTERS * CLUSTERS_PER_COVER_SWITCH   \
         + MAX_COVER_CLUSTERS * CLUSTERS_PER_COVER)

// number of hal_zigbee_attribute entries each *_add_to_endpoint() adds, at most
#define ATTRS_PER_SWITCH             16 // OnOffSwitchConfig 12
                                        // MultistateInput 4
#define ATTRS_PER_RELAY              5  // OnOff 4 (2 without indicator LED)
                                        // Groups 1
#define ATTRS_PER_COVER_SWITCH       10 // CoverSwitchConfig 6
                                        // MultistateInput 4
#define ATTRS_PER_COVER              8  // WindowCovering 8
#define ATTRS_FIXED                  25 // Basic 14 (13 without status LED)
                                        // OTA 3
                                        // PowerCfg 3 (battery)
                                        // PollControl 5 (end device)

// size of the attribute pool shared by all endpoints (HAL attribute tables)
#define MAX_ATTRS_TOTAL                                          \
        (ATTRS_FIXED                                             \
         + MAX_SWITCH_CLUSTERS * ATTRS_PER_SWITCH                \
         + MAX_RELAY_CLUSTERS * ATTRS_PER_RELAY                  \
         + MAX_COVER_SWITCH_CLUSTERS * ATTRS_PER_COVER_SWITCH    \
         + MAX_COVER_CLUSTERS * ATTRS_PER_COVER)

#endif
