"""Top and side view of the two reference vehicles."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch

import vehkit

ROOT = Path(__file__).resolve().parents[1]
CARS = {"road_car": "Segment C road car", "race_car": "FSAE-style single-seater"}
TYRE_W = {"road_car": 0.205, "race_car": 0.19}  # drawing only, not vehicle data


def dim(ax, p0, p1, text, offset=(0, 0)):
    ax.annotate("", p1, p0, arrowprops=dict(arrowstyle="<->", lw=0.8, shrinkA=0, shrinkB=0))
    ax.text((p0[0] + p1[0]) / 2 + offset[0], (p0[1] + p1[1]) / 2 + offset[1], text,
            ha="center", va="center", fontsize=8, bbox=dict(fc="white", ec="none", pad=1))


def cg(ax):
    ax.plot(0, 0, "o", ms=9, mfc="white", mec="black", zorder=5)
    ax.plot(0, 0, "+", ms=9, color="black", zorder=6)
    ax.text(0.06, 0.06, "CG", fontsize=8)


fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharex="col",
                         height_ratios=[2.0, 1.2], layout="constrained")

for col, (name, title) in enumerate(CARS.items()):
    car = vehkit.load(ROOT / f"data/{name}.json")
    top, side = axes[0, col], axes[1, col]
    centres = vehkit.geometry.wheel_centres_strict(car)
    xs = vehkit.geometry.cg_to_axles(car)
    h = car.geometry.cg_height
    assert h is not None  # guaranteed by wheel_centres_strict
    radii = [w.loaded_radius for a in car.axles for w in a.wheels if w.loaded_radius is not None]
    width, r_max = TYRE_W[name], max(radii)

    for (x, y, z), r in zip(centres, radii):
        top.add_patch(FancyBboxPatch((x - r, y - width / 2), 2 * r, width,
                                     boxstyle="round,pad=0,rounding_size=0.05", fc="0.25"))
        side.add_patch(Circle((x, z), r, fc="none", ec="0.25", lw=1.5))
        side.plot(x, z, ".", color="0.25")
    for axle, x in zip(car.axles, xs):
        top.plot([x, x], [axle.wheels[-1].y, axle.wheels[0].y], color="0.6", lw=1, zorder=0)

    y_dim = -(max(abs(y) for _, y, _ in centres) + width)
    dim(top, (xs[-1], y_dim), (xs[0], y_dim), f"L = {vehkit.geometry.wheelbase(car):.2f} m")
    for axle, x, t, s in zip(car.axles, xs, vehkit.geometry.track_widths(car), (1, -1)):
        xd = x + s * (r_max + 0.12)
        dim(top, (xd, axle.wheels[-1].y), (xd, axle.wheels[0].y), f"{t:.2f} m")

    front, rear = vehkit.static_loads.axles(car)
    side.axhline(-h, color="0.4", lw=1)
    dim(side, (0, -h), (0, 0), f"h = {h:.2f} m", offset=(0.3, -0.02))
    for axle, x, f in zip(car.axles, xs, (front, rear)):
        r = axle.wheels[0].loaded_radius
        assert r is not None
        length = 1.8 * r * f / max(front, rear)
        side.annotate("", xy=(x, -h + length), xytext=(x, -h), zorder=4,
                      arrowprops=dict(arrowstyle="-|>", color="tab:red",
                                      lw=2, shrinkA=0, shrinkB=0))
        side.text(x, -h - 0.13, f"{f:.0f} N", ha="center", va="top",
                  fontsize=8, color="tab:red")

    mass = car.load_configurations.reference.mass
    top.set_title(f"{title}\n{mass:.0f} kg, front {100 * front / (front + rear):.1f} %",
                  fontsize=10)
    for ax in (top, side):
        cg(ax)
        ax.set_aspect("equal")
        ax.spines[["top", "right"]].set_visible(False)
        ax.tick_params(labelsize=8)
    pad = r_max + 0.4
    top.set_xlim(xs[-1] - pad, xs[0] + pad)
    top.set_ylim(y_dim - 0.2, -y_dim)
    side.set_ylim(-h - 0.32, 0.3)
    side.set_xlabel("x [m] (forward →)")

axes[0, 0].set_ylabel("y [m] (left +)")
axes[1, 0].set_ylabel("z [m]")
out = ROOT / "results/vehicle_layout.png"
out.parent.mkdir(exist_ok=True)
fig.savefig(out, dpi=200)

print(f"Figure saved to {out}")
