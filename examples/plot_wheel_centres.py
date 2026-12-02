"""Example script: plot the wheel centre positions of a vehicle."""

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D
from pathlib import Path
import vehkit


def main() -> None:
    # 1. Load the vehicle
    car = vehkit.load("data/road_car.json")
    centres = vehkit.geometry.wheel_centres(car)
    
    # 2. Extract coordinates
    xs = [c[0] for c in centres]
    ys = [c[1] for c in centres]
    
    x_front, x_rear = max(xs), min(xs)
    y_left, y_right = max(ys), min(ys)
    
    # 3. Setup the plot
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_aspect('equal')
    
    # 4. Car body dimensions
    body_x = x_rear - 0.8
    body_y = y_right - 0.2
    body_w = (x_front - x_rear) + 1.6
    body_h = (y_left - y_right) + 0.4
    
    # 5. Draw the car body
    car_body = FancyBboxPatch(
        (body_x, body_y), 
        body_w, 
        body_h,
        boxstyle="round,pad=0.0,rounding_size=0.5",
        facecolor='#f8f9fa', 
        edgecolor='#343a40', 
        linewidth=2,
        zorder=1
    )
    ax.add_patch(car_body)
    
    # 6. Draw the CG Crosshair (contained within the body)
    # zorder=1.5 ensures it is above the body but below the tires
    ax.plot([body_x, body_x + body_w], [0, 0], color='red', linestyle='--', alpha=0.4, linewidth=1.5, zorder=1.5)
    ax.plot([0, 0], [body_y, body_y + body_h], color='red', linestyle='--', alpha=0.4, linewidth=1.5, zorder=1.5)
    
    # 7. Draw the tires
    tire_diameter_x = 0.6
    tire_width_y = 0.25
    
    for x, y, _ in centres:
        tire = Rectangle(
            (x - tire_diameter_x/2, y - tire_width_y/2),
            tire_diameter_x, 
            tire_width_y,
            facecolor='#495057',
            edgecolor='black',
            zorder=2
        )
        ax.add_patch(tire)
        ax.plot(x, y, marker='+', color='red', markersize=8, markeredgewidth=1.5, zorder=3)
    
    # 8. Draw the CG marker
    ax.plot(0, 0, marker='o', color='none', markeredgecolor='red', markeredgewidth=2, markersize=10, zorder=4)
    
    # 9. Text Annotations
    text_box = dict(boxstyle="round,pad=0.2", fc="white", ec="none", alpha=0.8)
    ax.text(x_front + 1.0, 0, "FRONT", va='center', ha='left', fontweight='bold', fontsize=12, bbox=text_box)
    ax.text(x_rear - 1.0, 0, "REAR", va='center', ha='right', fontweight='bold', fontsize=12, bbox=text_box)
    
    # Put CG text just to the right of the marker
    ax.text(0.15, 0.15, "CG", va='center', ha='left', color='red', fontweight='bold', bbox=text_box)
    
    # 10. Formatting
    ax.set_xlabel("Longitudinal x [m] (Positive = Forward)")
    ax.set_ylabel("Lateral y [m] (Positive = Left)")
    ax.set_title(f"Vehicle Plan View - {car.geometry.method.capitalize()} Geometry", pad=20)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    ax.set_xlim(x_rear - 1.8, x_front + 1.8)
    ax.set_ylim(y_right - 0.8, y_left + 0.8)
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # 11. Cleaner Legend
    legend_elements = [
        Line2D([0], [0], marker='s', color='w', markerfacecolor='#495057', markersize=12, label='Tire'),
        Line2D([0], [0], marker='+', color='red', markeredgewidth=1.5, markersize=10, linestyle='None', label='Wheel Centre'),
        Line2D([0], [0], marker='o', color='w', markeredgecolor='red', markeredgewidth=2, markersize=10, linestyle='None', label='CG')
    ]
    ax.legend(handles=legend_elements, loc='upper left', bbox_to_anchor=(1.02, 1), frameon=False)
    
    # 12. Save
    out_path = Path("results/vehicle_plan.png")
    out_path.parent.mkdir(exist_ok=True)
    plt.savefig(out_path, dpi=200, bbox_inches='tight')
    print(f"Plot saved to {out_path}")


if __name__ == "__main__":
    main()