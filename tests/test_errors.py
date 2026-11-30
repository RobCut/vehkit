"""Tests for the custom exception hierarchy."""

import pytest
from vehkit.errors import (
    VehkitError,
    InvalidParameterError,
    UnsupportedSchemaVersionError,
    # Import the others as needed or test them generically below
)


def test_base_error():
    """Test the base exception."""
    error = VehkitError("Something went wrong")
    assert isinstance(error, Exception)
    assert error.code == "vehkit:unknown"
    assert str(error) == "Something went wrong"


def test_invalid_parameter_error():
    """Test a specific subclass."""
    error = InvalidParameterError("Bad value")
    assert isinstance(error, VehkitError)  # It inherits from the base!
    assert error.code == "vehkit:invalidParameter"


def test_all_codes_are_unique():
    """Ensure no two subclasses share the same error code."""
    subclasses = VehkitError.__subclasses__()
    codes = [cls.code for cls in subclasses]
    
    assert len(codes) == len(set(codes)), "Duplicate error codes found!"
    assert len(subclasses) == 9, "Expected exactly 9 subclasses"