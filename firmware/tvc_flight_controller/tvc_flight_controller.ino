#include <Arduino.h>
#include <Wire.h>
#include <ESP32Servo.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include "../tvc_controller.hpp"

constexpr int PIN_SERVO_PITCH = 18;
constexpr int PIN_SERVO_ROLL  = 19;
constexpr int SERVO_CENTER_DEG = 90;
constexpr unsigned long LOOP_US = 10000; // 100 Hz

Adafruit_MPU6050 mpu;
Servo servo_pitch, servo_roll;
tvc::AttitudeFilter filter(0.96f);
tvc::AxisPID pid_pitch, pid_roll;
unsigned long last_us = 0;

void setup() {
    Serial.begin(115200);
    Wire.begin();
    if (!mpu.begin()) {
        Serial.println("[ERR] MPU-6050 not found. Check SDA/SCL wiring.");
        while (true) { delay(500); }
    }
    mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
    mpu.setGyroRange(MPU6050_RANGE_500_DEG);
    mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

    servo_pitch.attach(PIN_SERVO_PITCH, 500, 2400);
    servo_roll.attach(PIN_SERVO_ROLL, 500, 2400);
    servo_pitch.write(SERVO_CENTER_DEG);
    servo_roll.write(SERVO_CENTER_DEG);

    Serial.println("time_ms,pitch_deg,roll_deg,cmd_pitch_deg,cmd_roll_deg");
    last_us = micros();
}

void loop() {
    unsigned long now = micros();
    if (now - last_us < LOOP_US) return;
    float dt = (now - last_us) * 1e-6f;
    last_us = now;

    sensors_event_t a, g, temp;
    mpu.getEvent(&a, &g, &temp);

    float accel_pitch = atan2f(-a.acceleration.x, sqrtf(a.acceleration.y * a.acceleration.y + a.acceleration.z * a.acceleration.z)) * 57.2958f;
    float accel_roll  = atan2f(a.acceleration.y, a.acceleration.z) * 57.2958f;
    float gyro_pitch  = g.gyro.y * 57.2958f;
    float gyro_roll   = g.gyro.x * 57.2958f;

    filter.update(accel_pitch, accel_roll, gyro_pitch, gyro_roll, dt);

    float cmd_p = pid_pitch.update(0.0f, filter.pitch_deg(), dt);
    float cmd_r = pid_roll.update(0.0f, filter.roll_deg(), dt);

    servo_pitch.write(static_cast<int>(SERVO_CENTER_DEG + cmd_p));
    servo_roll.write(static_cast<int>(SERVO_CENTER_DEG + cmd_r));

    Serial.printf("%lu,%.2f,%.2f,%.2f,%.2f\n", millis(), filter.pitch_deg(), filter.roll_deg(), cmd_p, cmd_r);
}
