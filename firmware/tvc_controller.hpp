#pragma once
#include <cmath>
#include <algorithm>

namespace tvc {

struct PIDConfig {
    float kp = 2.4f;
    float ki = 0.35f;
    float kd = 0.42f;
    float max_deg = 12.0f;      // Physical gimbal mechanical limit (+/- 12 deg)
    float max_integral = 15.0f; // Anti-windup clamp
};

class AxisPID {
public:
    explicit AxisPID(const PIDConfig& cfg = PIDConfig{}) : cfg_(cfg) {}

    void reset() {
        integral_ = 0.0f;
        prev_error_ = 0.0f;
    }

    // Returns commanded gimbal deflection in degrees, clamped to +/- max_deg
    float update(float setpoint_deg, float measured_deg, float dt_s) {
        if (dt_s <= 0.0f) return 0.0f;
        float error = setpoint_deg - measured_deg;
        integral_ = std::clamp(integral_ + error * dt_s, -cfg_.max_integral, cfg_.max_integral);
        float derivative = (error - prev_error_) / dt_s;
        prev_error_ = error;

        float out = (cfg_.kp * error) + (cfg_.ki * integral_) + (cfg_.kd * derivative);
        return std::clamp(out, -cfg_.max_deg, cfg_.max_deg);
    }

private:
    PIDConfig cfg_;
    float integral_ = 0.0f;
    float prev_error_ = 0.0f;
};

// 96% Gyro / 4% Accelerometer Complementary Filter (100 Hz)
class AttitudeFilter {
public:
    explicit AttitudeFilter(float alpha = 0.96f) : alpha_(alpha) {}

    void update(float accel_pitch_deg, float accel_roll_deg,
                float gyro_pitch_dps, float gyro_roll_dps, float dt_s) {
        pitch_deg_ = alpha_ * (pitch_deg_ + gyro_pitch_dps * dt_s) + (1.0f - alpha_) * accel_pitch_deg;
        roll_deg_  = alpha_ * (roll_deg_  + gyro_roll_dps  * dt_s) + (1.0f - alpha_) * accel_roll_deg;
    }

    float pitch_deg() const { return pitch_deg_; }
    float roll_deg()  const { return roll_deg_; }

private:
    float alpha_;
    float pitch_deg_ = 0.0f;
    float roll_deg_  = 0.0f;
};

} // namespace tvc
