"""Unit tests for angle geometry (section 88)."""
import math
from app.ai.features.angles import calculate_angle


def test_right_angle():
    # B at origin, A straight up, C straight right -> 90 degrees
    angle = calculate_angle((0, 1), (0, 0), (1, 0))
    assert math.isclose(angle, 90.0, abs_tol=0.5)


def test_straight_line_angle():
    angle = calculate_angle((-1, 0), (0, 0), (1, 0))
    assert math.isclose(angle, 180.0, abs_tol=0.5)


def test_zero_length_vector_returns_zero():
    angle = calculate_angle((0, 0), (0, 0), (1, 0))
    assert angle == 0.0
