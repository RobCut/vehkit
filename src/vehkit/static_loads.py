"""Static axle load calculations for vehkit vehicles."""

from vehkit.models import Vehicle
from vehkit.errors import InvalidParameterError, UnsupportedAxleCountError
from vehkit.geometry import cg_to_axles

GRAVITY = 9.80665  # m/s²


def axles(vehicle: Vehicle) -> list[float]:
    """Calculate the static vertical load (in N) on each axle.
    
    Only supported for two-axle vehicles.
    
    Args:
        vehicle: A validated Vehicle object.
    
    Returns:
        List of two floats: [front_axle_load, rear_axle_load] in Newtons.
    
    Raises:
        UnsupportedAxleCountError: If the vehicle does not have exactly two axles.
    """
    if len(vehicle.axles) != 2:
        raise UnsupportedAxleCountError(
            f"Static axle loads require exactly 2 axles, found {len(vehicle.axles)}."
        )
        
    mass = vehicle.load_configurations.reference.mass
    weight = mass * GRAVITY
    
    # x_front > 0, x_rear < 0
    x_front, x_rear = cg_to_axles(vehicle)
    if not x_rear <= 0.0 <= x_front or x_front == x_rear:
        raise InvalidParameterError("CG is outside the wheelbase.")
    wheelbase = x_front - x_rear
    
    # Static equilibrium
    load_front = weight * (-x_rear) / wheelbase
    load_rear = weight * x_front / wheelbase
    
    return [load_front, load_rear]