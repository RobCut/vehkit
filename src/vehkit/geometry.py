"""Geometry calculations for vehkit vehicles."""

from vehkit.models import Vehicle
from vehkit.errors import MissingDataError


def _resolve_axle_x(vehicle: Vehicle) -> list[float]:
    """Return the longitudinal coordinate of each axle, resolving derived positions."""
    if vehicle.geometry.method == "direct":
        x_vals = []
        for axle in vehicle.axles:
            # The validator ensures x is not None for direct geometry
            assert axle.x is not None, "Validator failed to ensure axle.x is present."
            x_vals.append(axle.x)
        return x_vals
    
    # static_load_based
    L = vehicle.geometry.wheelbase
    lam = vehicle.geometry.front_weight_distribution
    
    # The validator ensures L and lam are not None for static_load_based
    assert L is not None, "Validator failed to ensure wheelbase is present."
    assert lam is not None, "Validator failed to ensure front_weight_distribution is present."
        
    x_front = (1.0 - lam) * L
    x_rear = -lam * L
    
    return [x_front, x_rear]


def wheelbase(vehicle: Vehicle) -> float:
    """Distance between the first and last axle in meters."""
    if vehicle.geometry.method == "direct":
        x_front = vehicle.axles[0].x
        x_rear = vehicle.axles[-1].x
        
        assert x_front is not None, "Validator failed to ensure axle.x is present."
        assert x_rear is not None, "Validator failed to ensure axle.x is present."
        
        return x_front - x_rear
    
    wb = vehicle.geometry.wheelbase
    assert wb is not None, "Validator failed to ensure wheelbase is present."
    return wb


def cg_to_axles(vehicle: Vehicle) -> list[float]:
    """Signed longitudinal distance from CG to each axle in meters."""
    return _resolve_axle_x(vehicle)


def track_widths(vehicle: Vehicle) -> list[float]:
    """Lateral distance between wheels on each axle in meters."""
    widths = []
    for axle in vehicle.axles:
        width = axle.wheels[0].y - axle.wheels[-1].y
        widths.append(width)
    return widths


def wheel_centres(vehicle: Vehicle) -> list[tuple[float, float, float | None]]:
    """3D coordinates (x, y, z) of all wheel centres in the global frame."""
    x_coords = _resolve_axle_x(vehicle)
    h_cg = vehicle.geometry.cg_height
    
    centres = []
    for axle, x in zip(vehicle.axles, x_coords):
        for wheel in axle.wheels:
            if h_cg is None or wheel.loaded_radius is None:
                z = None
            else:
                z = wheel.loaded_radius - h_cg
            centres.append((x, wheel.y, z))
            
    return centres


def wheel_centres_strict(vehicle: Vehicle) -> list[tuple[float, float, float]]:
    """Same as wheel_centres, but raises MissingDataError if z is unknown."""
    h_cg = vehicle.geometry.cg_height
    if h_cg is None:
        raise MissingDataError("CG height is explicitly unknown.")
        
    x_coords = _resolve_axle_x(vehicle)
    centres = []
    for axle, x in zip(vehicle.axles, x_coords):
        for wheel in axle.wheels:
            if wheel.loaded_radius is None:
                raise MissingDataError(
                    f"Loaded radius for wheel '{wheel.id}' is explicitly unknown."
                )
            z = wheel.loaded_radius - h_cg
            centres.append((x, wheel.y, z))
            
    return centres