"""Validation logic for vehkit vehicle models."""

import re
from vehkit.models import Vehicle
from vehkit.errors import (
    ConflictingGeometryDefinitionError,
    UnsupportedAxleCountError,
    AxleOrderMismatchError,
    WheelOrderMismatchError,
)

# Regex to extract prefix and integer suffix from an identifier
ID_PATTERN = re.compile(r"^(.*)_(\d+)$")


def _canonical_key(identifier: str) -> tuple[str, int]:
    """Extract (prefix, integer) for canonical sorting of identifiers."""
    match = ID_PATTERN.match(identifier)
    if not match:
        return (identifier, 0)
    prefix, suffix = match.groups()
    return (prefix, int(suffix))


def validate_geometry(vehicle: Vehicle) -> None:
    """Validate geometry method exclusivity and axle count."""
    geom = vehicle.geometry
    
    if geom.method == "direct":
        if geom.wheelbase is not None:
            raise ConflictingGeometryDefinitionError(
                "Field 'geometry.wheelbase' is forbidden when method is 'direct'."
            )
        if geom.front_weight_distribution is not None:
            raise ConflictingGeometryDefinitionError(
                "Field 'geometry.front_weight_distribution' is forbidden when method is 'direct'."
            )
            
    elif geom.method == "static_load_based":
        if geom.wheelbase is None:
            raise ConflictingGeometryDefinitionError(
                "Field 'geometry.wheelbase' is required when method is 'static_load_based'."
            )
        if geom.front_weight_distribution is None:
            raise ConflictingGeometryDefinitionError(
                "Field 'geometry.front_weight_distribution' is required when method is 'static_load_based'."
            )
        if len(vehicle.axles) != 2:
            raise UnsupportedAxleCountError(
                f"Method 'static_load_based' requires exactly 2 axles, found {len(vehicle.axles)}."
            )
            
        # Check that axles don't have 'x' assigned in static_load_based
        for axle in vehicle.axles:
            if axle.x is not None:
                raise ConflictingGeometryDefinitionError(
                    f"Axle '{axle.id}' has field 'x' which is forbidden in 'static_load_based'."
                )
    else:
        # In a real scenario, this would be caught earlier, but just in case.
        raise ValueError(f"Unknown geometry method: {geom.method}")


def validate_ordering(vehicle: Vehicle) -> None:
    """Validate axle and wheel ordering."""
    # 1. Axle ordering (only for 'direct' method)
    if vehicle.geometry.method == "direct":
        for i in range(len(vehicle.axles) - 1):
            curr_axle = vehicle.axles[i]
            next_axle = vehicle.axles[i + 1]
            # x must be decreasing (front to rear)
            if curr_axle.x < next_axle.x:
                raise AxleOrderMismatchError(
                    f"Axle '{curr_axle.id}' (x={curr_axle.x}) is behind "
                    f"axle '{next_axle.id}' (x={next_axle.x}). Axles must be ordered front to rear."
                )

    # 2. Wheel ordering (applies to all methods)
    for axle in vehicle.axles:
        for i in range(len(axle.wheels) - 1):
            curr_wheel = axle.wheels[i]
            next_wheel = axle.wheels[i + 1]
            
            # y must be non-increasing (left to right)
            if curr_wheel.y < next_wheel.y:
                raise WheelOrderMismatchError(
                    f"Wheel '{curr_wheel.id}' (y={curr_wheel.y}) is to the right of "
                    f"wheel '{next_wheel.id}' (y={next_wheel.y}). Wheels must be ordered left to right."
                )
                
            # If y is identical, use canonical identifier ordering
            if curr_wheel.y == next_wheel.y:
                if _canonical_key(curr_wheel.id) > _canonical_key(next_wheel.id):
                    raise WheelOrderMismatchError(
                        f"Wheels '{curr_wheel.id}' and '{next_wheel.id}' have the same y coordinate "
                        f"but are not in canonical identifier order."
                    )


def validate_vehicle(vehicle: Vehicle) -> None:
    """Run all semantic validations in the correct order."""
    validate_geometry(vehicle)
    validate_ordering(vehicle)
    # TODO: Add inertia validation, tyre validation, etc.