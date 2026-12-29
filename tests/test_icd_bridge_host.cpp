#include <cassert>
#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <string>

// Minimal Arduino stubs for host compilation
static unsigned long g_mock_millis = 12450;
unsigned long millis() { return g_mock_millis; }

struct MockSerial {
    std::string last_line;
    void printf(const char* fmt, ...) {
        char buf[256];
        va_list args;
        va_start(args, fmt);
        vsnprintf(buf, sizeof(buf), fmt, args);
        va_end(args);
        last_line = buf;
    }
} Serial;

#include "../firmware/tvc_icd_bridge.h"

int main() {
    emit_icd_v1_packet("tvc-gimbal-01", 0.120f, -0.045f, 1.002f, 34.50f, 12.420f, 0);

    const std::string expected =
        "{\"ts_ms\":12450,\"node_id\":\"tvc-gimbal-01\","
        "\"ax_g\":0.120,\"ay_g\":-0.045,\"az_g\":1.002,"
        "\"temp_c\":34.50,\"bus_v\":12.420,\"rpm\":0}\n";

    if (Serial.last_line != expected) {
        std::fprintf(stderr, "ICD v1.0 mismatch!\nGot:      %sExpected: %s",
                     Serial.last_line.c_str(), expected.c_str());
        return 1;
    }

    std::printf("PASS: tvc_icd_bridge.h emitted valid ICD v1.0 NDJSON:\n%s",
                Serial.last_line.c_str());
    return 0;
}
