import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# DFM Dimensions (mm) - Nested 2-Axis 6061-T6 Gimbal
INNER_ID = 54.0
INNER_OD = 72.0
OUTER_ID = 88.0
OUTER_OD = 106.0
STOCK_W  = 127.0  # 5.000 in
THICK_Z  = 12.7   # 0.500 in

def write_dxf(path="cad/tvc_gimbal_2d_cam.dxf"):
    lines = ["0", "SECTION", "2", "ENTITIES"]
    circles = [
        ("INNER_ID", INNER_ID / 2.0),
        ("INNER_OD", INNER_OD / 2.0),
        ("OUTER_ID", OUTER_ID / 2.0),
        ("OUTER_OD", OUTER_OD / 2.0),
    ]
    for layer, r in circles:
        lines += ["0", "CIRCLE", "8", layer, "10", "0.0", "20", "0.0", "30", "0.0", "40", f"{r:.4f}"]

    # Stock boundary rectangle centered at (0,0)
    h = STOCK_W / 2.0
    corners = [(-h, -h), (h, -h), (h, h), (-h, h)]
    for i in range(4):
        x1, y1 = corners[i]
        x2, y2 = corners[(i + 1) % 4]
        lines += ["0", "LINE", "8", "STOCK_5X5IN",
                  "10", f"{x1:.4f}", "20", f"{y1:.4f}", "30", "0.0",
                  "11", f"{x2:.4f}", "21", f"{y2:.4f}", "31", "0.0"]

    lines += ["0", "ENDSEC", "0", "EOF"]
    with open(path, "w", encoding="ascii") as f:
        f.write("\n".join(lines) + "\n")
    print(f"[OK] Saved 1:1 mm CAM DXF to {path}")

def draw_blueprint(path="cad/tvc_gimbal_blueprint.png"):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 6.5), gridspec_kw={"width_ratios": [1.35, 1]})
    bg, fg, accent = "#0b192c", "#e6f1ff", "#64ffda"
    fig.patch.set_facecolor(bg)

    for ax in (ax1, ax2):
        ax.set_facecolor(bg)
        ax.tick_params(colors=fg, labelsize=8)
        for spine in ax.spines.values():
            spine.set_color("#335577")

    # --- LEFT: Top Orthographic View ---
    h = STOCK_W / 2.0
    ax1.add_patch(patches.Rectangle((-h, -h), STOCK_W, STOCK_W, fill=False, edgecolor="#4d79a8", linestyle="--", linewidth=1.2, label="Stock: 5.00\" x 5.00\" x 0.50\" 6061-T6"))

    # Rings (filled annuli)
    for r_out, r_in, col in [(OUTER_OD/2, OUTER_ID/2, "#1e3a5f"), (INNER_OD/2, INNER_ID/2, "#244775")]:
        ax1.add_patch(patches.Wedge((0, 0), r_out, 0, 360, width=r_out - r_in, facecolor=col, edgecolor=fg, linewidth=1.6))

    # Centerlines & Pivot Axes
    ax1.axhline(0, color=accent, linestyle="-.", linewidth=0.9, alpha=0.8)
    ax1.axvline(0, color="#ff9f43", linestyle="-.", linewidth=0.9, alpha=0.8)

    # Radial pivot markers (X = Pitch, Y = Roll)
    for x in (-44, -36, 36, 44):
        ax1.plot([x - 4, x + 4], [0, 0], color=accent, linewidth=2.5)
    for y in (-53, -44, 44, 53):
        ax1.plot([0, 0], [y - 4, y + 4], color="#ff9f43", linewidth=2.5)

    # Dimension callouts
    ax1.annotate("INNER ID: Ø54.0 mm\n(50mm EDF Mount)", xy=(19, 19), xytext=(38, 46),
                 color=fg, fontsize=8.5, arrowprops=dict(arrowstyle="->", color=fg))
    ax1.annotate("INNER OD: Ø72.0 mm\n(8.0mm CAM Channel)", xy=(-25.5, 25.5), xytext=(-68, 48),
                 color=fg, fontsize=8.5, arrowprops=dict(arrowstyle="->", color=fg))
    ax1.annotate("OUTER ID: Ø88.0 mm\nOUTER OD: Ø106.0 mm", xy=(37.5, -37.5), xytext=(22, -62),
                 color=fg, fontsize=8.5, arrowprops=dict(arrowstyle="->", color=fg))
    ax1.text(-61, 3, "PITCH AXIS (M3 Pivot)", color=accent, fontsize=8, fontweight="bold")
    ax1.text(3, 55, "ROLL AXIS (M3/M4 Pivot)", color="#ff9f43", fontsize=8, fontweight="bold")

    ax1.set_xlim(-74, 74)
    ax1.set_ylim(-74, 74)
    ax1.set_aspect("equal")
    ax1.set_title("TOP VIEW — NESTED 2-AXIS TVC GIMBAL (OP 1 CNC)", color=fg, fontsize=11, fontweight="bold", pad=10)
    ax1.set_xlabel("X (mm)", color=fg)
    ax1.set_ylabel("Y (mm)", color=fg)
    ax1.legend(loc="lower left", facecolor="#102540", edgecolor="#335577", labelcolor=fg, fontsize=8)

    # --- RIGHT: Section A-A (Side View) & Title Block ---
    for x1, x2 in [(-53, -44), (-36, -27), (27, 36), (44, 53)]:
        ax2.add_patch(patches.Rectangle((x1, 0), x2 - x1, THICK_Z, facecolor="#244775", edgecolor=fg, linewidth=1.5, hatch="///"))
    # Pivot bolt centerlines at Z = 6.35 mm
    ax2.plot([-55, -25], [THICK_Z/2, THICK_Z/2], color=accent, linestyle="--", linewidth=1.2)
    ax2.plot([25, 55], [THICK_Z/2, THICK_Z/2], color=accent, linestyle="--", linewidth=1.2)
    ax2.annotate("Z = 12.7 mm (0.500\")\nPivot Hole @ Z = 6.35 mm", xy=(53, 6.35), xytext=(12, 24),
                 color=fg, fontsize=8.5, arrowprops=dict(arrowstyle="->", color=accent))
    ax2.annotate("8.0 mm Channel\n(Clears 1/4\" End Mill)", xy=(40, 12.7), xytext=(-22, 24),
                 color=fg, fontsize=8.5, arrowprops=dict(arrowstyle="->", color=fg))

    # Title block text box
    specs = (
        "PART: 2-AXIS TVC GIMBAL RINGS (REV A)\n"
        "MATERIAL: 6061-T6 ALUMINUM PLATE\n"
        "STOCK: 127 x 127 x 12.7 mm (5x5x0.5 in)\n"
        "TOLERANCE: ±0.10 mm (±0.004 in)\n"
        "GIMBAL TRAVEL: ±12° NOMINAL (±15° MAX)\n"
        "OP 1: 3-AXIS CNC (1/4\" 3FL CARBIDE)\n"
        "OP 2: KNEE MILL RADIAL PIVOT DRILLING"
    )
    ax2.text(-56, -28, specs, color=fg, fontsize=8.5, family="monospace",
             bbox=dict(boxstyle="round,pad=0.6", facecolor="#102540", edgecolor=accent, linewidth=1.2))

    ax2.set_xlim(-62, 62)
    ax2.set_ylim(-38, 36)
    ax2.set_aspect("equal")
    ax2.set_title("SECTION A-A & MACHINING SPECS", color=fg, fontsize=11, fontweight="bold", pad=10)
    ax2.set_xlabel("X (mm)", color=fg)
    ax2.set_ylabel("Z (mm)", color=fg)

    fig.tight_layout()
    plt.savefig(path, dpi=180, facecolor=bg)
    print(f"[OK] Saved blueprint PNG to {path}")

if __name__ == "__main__":
    write_dxf()
    draw_blueprint()
