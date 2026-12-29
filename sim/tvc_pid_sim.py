import csv
import math
import matplotlib.pyplot as plt

# 2-Axis Tethered TVC Gimbal Rigid-Body Parameters
I_PITCH = 0.012      # Moment of inertia (kg*m^2)
DAMPING = 0.015      # Pivot friction damping (N*m*s/rad)
THRUST_N = 7.55      # ~770 g static thrust from 50mm 3S EDF (N)
LEVER_ARM = 0.14     # Distance from pivot to gimbal nozzle (m)
MAX_GIMBAL_DEG = 12.0

# PID Gains (tuned for fast settling with minimal overshoot)
KP, KI, KD = 2.4, 0.35, 0.42
DT = 0.01            # 100 Hz control loop
STEPS = 500          # 5.0 seconds

theta = 0.0          # Pitch angle (rad)
omega = 0.0          # Angular rate (rad/s)
integral = 0.0
prev_err = 0.0

t_log, deg_log, cmd_log = [], [], []

for i in range(STEPS):
    t = i * DT
    # Inject physical poke disturbance at t = 1.0 s (for 0.08 s)
    disturbance_torque = 0.28 if (1.0 <= t < 1.08) else 0.0

    # PID controller (target = 0.0 rad)
    err = 0.0 - theta
    integral += err * DT
    deriv = (err - prev_err) / DT
    prev_err = err

    gimbal_rad = KP * err + KI * integral + KD * deriv
    max_rad = math.radians(MAX_GIMBAL_DEG)
    gimbal_rad = max(-max_rad, min(max_rad, gimbal_rad))

    # Torque = Thrust * Lever * sin(gimbal) - damping + disturbance
    control_torque = THRUST_N * LEVER_ARM * math.sin(gimbal_rad)
    alpha = (control_torque - DAMPING * omega + disturbance_torque) / I_PITCH
    omega += alpha * DT
    theta += omega * DT

    t_log.append(t)
    deg_log.append(math.degrees(theta))
    cmd_log.append(math.degrees(gimbal_rad))

with open("sim/tvc_sim_baseline.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["time_s", "pitch_deg", "gimbal_cmd_deg"])
    w.writerows(zip(t_log, deg_log, cmd_log))

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
ax1.plot(t_log, deg_log, color="#1f77b4", linewidth=2, label="Simulated Pitch Angle (deg)")
ax1.axhline(0, color="gray", linestyle="--", alpha=0.5)
ax1.axvspan(1.0, 1.08, color="#d62728", alpha=0.2, label="External Disturbance Impulse")
ax1.set_ylabel("Attitude Error (deg)")
ax1.set_title("2-Axis Active TVC Testbed — Simulated Disturbance Rejection (100 Hz PID)")
ax1.legend()
ax1.grid(True, alpha=0.3)

ax2.plot(t_log, cmd_log, color="#ff7f0e", linewidth=2, label="Servo Gimbal Command (deg)")
ax2.axhline(MAX_GIMBAL_DEG, color="gray", linestyle=":", alpha=0.6)
ax2.axhline(-MAX_GIMBAL_DEG, color="gray", linestyle=":", alpha=0.6)
ax2.set_ylabel("Gimbal Deflection (deg)")
ax2.set_xlabel("Time (s)")
ax2.legend()
ax2.grid(True, alpha=0.3)

fig.tight_layout()
plt.savefig("sim/tvc_sim_step_response.png", dpi=150)
print(f"[OK] Peak deflection: {max(abs(d) for d in deg_log):.2f} deg | Saved sim/tvc_sim_step_response.png")
