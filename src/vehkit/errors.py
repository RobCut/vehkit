"""Custom exceptions for vehkit."""


class VehkitError(Exception):
    """Base exception for all vehkit errors."""
    
    # Default code, overridden by subclasses
    code: str = "vehkit:unknown"

    def __init__(self, message: str) -> None:
        """Initialize the error with a message."""
        super().__init__(message)


class AxleOrderMismatchError(VehkitError):
    """Raised when axles are not ordered front to rear."""
    code: str = "vehkit:axleOrderMismatch"


class ConflictingGeometryDefinitionError(VehkitError):
    """Raised when mutually exclusive geometry fields are present."""
    code: str = "vehkit:conflictingGeometryDefinition"


class InvalidInertiaError(VehkitError):
    """Raised when the inertia tensor violates physical constraints."""
    code: str = "vehkit:invalidInertia"


class InvalidJSONStructureError(VehkitError):
    """Raised when the JSON structure violates the schema."""
    code: str = "vehkit:invalidJSONStructure"


class InvalidParameterError(VehkitError):
    """Raised when a parameter has an invalid value or type."""
    code: str = "vehkit:invalidParameter"


class MissingDataError(VehkitError):
    """Raised when required calculation data is absent or unknown."""
    code: str = "vehkit:missingData"


class UnsupportedAxleCountError(VehkitError):
    """Raised when the axle count is not supported by the selected method."""
    code: str = "vehkit:unsupportedAxleCount"


class UnsupportedSchemaVersionError(VehkitError):
    """Raised when the schema version is not supported."""
    code: str = "vehkit:unsupportedSchemaVersion"


class WheelOrderMismatchError(VehkitError):
    """Raised when wheels are not ordered left to right."""
    code: str = "vehkit:wheelOrderMismatch"