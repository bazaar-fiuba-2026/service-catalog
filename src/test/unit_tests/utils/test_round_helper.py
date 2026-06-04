from decimal import InvalidOperation

import pytest

from src.main.utils.round_helper import round_up_2


class TestRoundHelper:
    def test_round_up_third_decimal(self):
        assert round_up_2(5.555) == 5.56

    def test_round_up_minimal(self):
        assert round_up_2(1.001) == 1.01

    def test_no_rounding_needed(self):
        assert round_up_2(5.55) == 5.55

    def test_integer_input(self):
        assert round_up_2(7) == 7.0

    def test_large_value_rolls_over(self):
        assert round_up_2(999.999) == 1000.0

    def test_exact_two_decimals_unchanged(self):
        assert round_up_2(10.00) == 10.0

    def test_returns_float(self):
        assert isinstance(round_up_2(3), float)

    def test_invalid_value_raises(self):
        with pytest.raises(InvalidOperation):
            round_up_2(object())  # type: ignore[arg-type]
