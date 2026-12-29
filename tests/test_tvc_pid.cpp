#include <cassert>
#include <cmath>
#include <cstdio>
#include "../firmware/tvc_controller.hpp"

int main() {
    tvc::AxisPID pid;
    // Small positive pitch error (rig tilted +5 deg -> command negative corrective deflection)
    float cmd = pid.update(0.0f, 5.0f, 0.01f);
    assert(cmd < 0.0f && cmd >= -12.0f);

    // Extreme tilt (+45 deg) must clamp cleanly to -12.0 deg gimbal limit
    float clamped = pid.update(0.0f, 45.0f, 0.01f);
    assert(std::fabs(clamped - (-12.0f)) < 1e-4f);

    // Complementary filter convergence test
    tvc::AttitudeFilter filter(0.96f);
    for (int i = 0; i < 200; ++i) {
        filter.update(10.0f, -5.0f, 0.0f, 0.0f, 0.01f);
    }
    assert(std::fabs(filter.pitch_deg() - 10.0f) < 0.1f);
    assert(std::fabs(filter.roll_deg()  - (-5.0f)) < 0.1f);

    std::printf("[PASS] All TVC C++17 PID & AttitudeFilter tests passed.\n");
    return 0;
}
