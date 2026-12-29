# Tethered 2-Axis Active TVC Testbed

Machined 6061-T6 aluminum 2-axis Thrust Vector Control (TVC) gimbal testbed driven by a 50 mm 3S Electric Ducted Fan (EDF), dual MG90S metal-gear servos, an MPU-6050 6-DOF IMU, and an ESP32 running a 100 Hz C++17 PID attitude controller.

## Architecture
- **Portable Flight Controller (`firmware/tvc_controller.hpp`):** Zero-dependency C++17 dual-axis PID controller with anti-windup, ±12° gimbal clamping, and a 96/4 complementary attitude filter shared between CI unit tests and ESP32 firmware.
- **Rigid-Body Baseline (`sim/tvc_pid_sim.py`):** 100 Hz rotational dynamics model simulating a 0.28 N·m physical disturbance impulse (peak deflection 2.77°).
- **ESP32 Firmware (`firmware/tvc_flight_controller/`):** Reads MPU-6050 over I2C, commands pitch/roll servos, and streams CSV telemetry for sim-vs-real validation.

## Simulated Disturbance Rejection Baseline
![TVC Simulated Step Response](sim/tvc_sim_step_response.png)

## Mechanical Blueprint & CAM Geometry (6061-T6)
Nested 2-axis gimbal rings machined from a single `5" x 5" x 0.500"` 6061-T6 aluminum plate (`±0.10 mm` tolerance, `±15°` mechanical clearance). Includes 1:1 millimeter CAM DXF (`cad/tvc_gimbal_2d_cam.dxf`) ready for Fusion 360 / Mastercam extrusion and toolpathing.

![2-Axis TVC Gimbal Blueprint](cad/tvc_gimbal_blueprint.png)
