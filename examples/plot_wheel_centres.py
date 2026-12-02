"""Example script: plot the wheel centre position of a vehicle."""

import matplotlib.pyplot as plt
from pathlib import Path
import vehkit


def main() -> None:
    # 1. Load the vehicle
    car = vehkit.load("data/road_car.json")

    # 2. Get the wheel centres (x, y, z)
    centres = vehkit.geometry.wheel_centres(car)

    # 3. Extract x and y for a 2D top-view plot
    xs = [c[0] for c in centres]
    ys = [c[1] for c in centres]

    # 4. Create the plot
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(xs, ys, s=200, c='black', marker='o', label='Wheel Centres')

    # Draw the CG (origin) and the wheelbase line
    ax.axhline(0, color='gray', linestyle='--')
    ax.axvline(0, color='gray', linestyle='--', label='CG')

    # Annotations and formatting
    ax.set_xlabel("Longitudinal x [m]")
    ax.set_ylabel("Lateral y [m]")
    ax.set_title(f"Wheel Centre Position - {car.geometry.method.capitalize()} Geometry")
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.legend()

    # 5. Save to results folder
    out_path = Path("results/vehicle_plan.png")
    out_path.parent.mkdir(exist_ok=True)
    plt.savefig(out_path, dpi=150, bbox_inches='tight')
    print(f"Plot saved to {out_path}")


if __name__ == '__main__':
    main()