import pytest

from backend.inventory import (
    _validate_movement_input,
    _validate_receive_input,
)


@pytest.mark.parametrize("quantity", [0, -1, 1.5, "2", True, None])
def test_movement_rejects_invalid_quantity(quantity):
    with pytest.raises(ValueError, match="Quantity must be a positive whole number"):
        _validate_movement_input(1, "SELL", quantity)


@pytest.mark.parametrize("batch_id", [0, -1, "1", True, None])
def test_movement_rejects_invalid_batch_id(batch_id):
    with pytest.raises(ValueError, match="Batch ID must be a positive whole number"):
        _validate_movement_input(batch_id, "SELL", 1)


@pytest.mark.parametrize("movement_type", ["RECEIVE", "RETURN", "sell", "", None])
def test_movement_rejects_unsupported_type(movement_type):
    with pytest.raises(ValueError, match="Movement type must be SELL or WASTE"):
        _validate_movement_input(1, movement_type, 1)


@pytest.mark.parametrize("movement_type", ["SELL", "WASTE"])
def test_movement_accepts_supported_types(movement_type):
    _validate_movement_input(1, movement_type, 1)


@pytest.mark.parametrize("quantity", [0, -2, 1.2, "3", True])
def test_receiving_rejects_invalid_quantity(quantity):
    with pytest.raises(ValueError, match="Quantity must be a positive whole number"):
        _validate_receive_input(1, 1, "BATCH-1", quantity, 2.50)


def test_receiving_rejects_blank_batch_code():
    with pytest.raises(ValueError, match="Batch code cannot be empty"):
        _validate_receive_input(1, 1, "   ", 5, 2.50)


def test_receiving_rejects_negative_unit_cost():
    with pytest.raises(ValueError, match="Unit cost cannot be negative"):
        _validate_receive_input(1, 1, "BATCH-1", 5, -0.01)


def test_receiving_accepts_valid_values():
    _validate_receive_input(1, 2, "BATCH-1", 5, 2.50)
