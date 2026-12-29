#ifndef TVC_ICD_BRIDGE_H
#define TVC_ICD_BRIDGE_H

#ifndef ARDUINO_HOST_MOCK
#include <Arduino.h>
#endif

// Emits a single NDJSON packet compliant with campus-telemetry-daq ICD v1.0
inline void emit_icd_v1_packet(
    const char* node_id,
    float ax_g,
    float ay_g,
    float az_g,
    float temp_c,
    float bus_v,
    int rpm
) {
    Serial.printf(
        "{\"ts_ms\":%lu,\"node_id\":\"%s\",\"ax_g\":%.3f,\"ay_g\":%.3f,\"az_g\":%.3f,\"temp_c\":%.2f,\"bus_v\":%.3f,\"rpm\":%d}\n",
        millis(), node_id, ax_g, ay_g, az_g, temp_c, bus_v, rpm
    );
}

#endif

