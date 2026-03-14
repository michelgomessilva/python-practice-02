# ============================================================
# Unit Tests — resumo_compra.py
# ============================================================
# Run with:  uv run pytest "Unit Tests/" -v
# ============================================================

import pytest

from resumo_compra import (
    calculate_discount_amount,
    calculate_gross_total,
    calculate_net_total,
    format_summary,
    get_discount_percentage,
)


# ------------------------------------------------------------------ #
#  calculate_gross_total                                               #
# ------------------------------------------------------------------ #

class TestCalculateGrossTotal:
    def test_normal_multiplication(self):
        assert calculate_gross_total(3, 100.0) == 300.0

    def test_single_item(self):
        assert calculate_gross_total(1, 49.99) == pytest.approx(49.99)

    def test_fractional_price(self):
        assert calculate_gross_total(4, 12.5) == pytest.approx(50.0)

    def test_raises_for_zero_quantity(self):
        with pytest.raises(ValueError, match="Quantity"):
            calculate_gross_total(0, 10.0)

    def test_raises_for_negative_quantity(self):
        with pytest.raises(ValueError, match="Quantity"):
            calculate_gross_total(-5, 10.0)

    def test_raises_for_zero_unit_price(self):
        with pytest.raises(ValueError, match="Unit price"):
            calculate_gross_total(2, 0.0)

    def test_raises_for_negative_unit_price(self):
        with pytest.raises(ValueError, match="Unit price"):
            calculate_gross_total(2, -9.99)


# ------------------------------------------------------------------ #
#  get_discount_percentage                                             #
# ------------------------------------------------------------------ #

class TestGetDiscountPercentage:
    # VIP always gets 20 % regardless of cart size
    def test_vip_small_cart(self):
        assert get_discount_percentage(50.0, is_vip=True) == 20

    def test_vip_large_cart(self):
        assert get_discount_percentage(1000.0, is_vip=True) == 20

    def test_vip_zero_cart(self):
        assert get_discount_percentage(0.0, is_vip=True) == 20

    # Regular customer tiers
    def test_regular_above_500(self):
        assert get_discount_percentage(500.0, is_vip=False) == 10

    def test_regular_well_above_500(self):
        assert get_discount_percentage(750.0, is_vip=False) == 10

    def test_regular_exactly_200(self):
        assert get_discount_percentage(200.0, is_vip=False) == 5

    def test_regular_between_200_and_500(self):
        assert get_discount_percentage(350.0, is_vip=False) == 5

    def test_regular_below_200(self):
        assert get_discount_percentage(199.99, is_vip=False) == 0

    def test_regular_zero_cart(self):
        assert get_discount_percentage(0.0, is_vip=False) == 0

    def test_raises_for_negative_gross_total(self):
        with pytest.raises(ValueError, match="negative"):
            get_discount_percentage(-1.0, is_vip=False)


# ------------------------------------------------------------------ #
#  calculate_discount_amount                                           #
# ------------------------------------------------------------------ #

class TestCalculateDiscountAmount:
    def test_ten_percent_of_500(self):
        assert calculate_discount_amount(500.0, 10) == pytest.approx(50.0)

    def test_five_percent_of_200(self):
        assert calculate_discount_amount(200.0, 5) == pytest.approx(10.0)

    def test_zero_percent(self):
        assert calculate_discount_amount(150.0, 0) == pytest.approx(0.0)

    def test_twenty_percent(self):
        assert calculate_discount_amount(300.0, 20) == pytest.approx(60.0)

    def test_raises_for_negative_gross_total(self):
        with pytest.raises(ValueError, match="negative"):
            calculate_discount_amount(-100.0, 10)

    def test_raises_for_discount_above_100(self):
        with pytest.raises(ValueError, match="0–100"):
            calculate_discount_amount(100.0, 101)

    def test_raises_for_negative_discount_pct(self):
        with pytest.raises(ValueError, match="0–100"):
            calculate_discount_amount(100.0, -1)


# ------------------------------------------------------------------ #
#  calculate_net_total                                                 #
# ------------------------------------------------------------------ #

class TestCalculateNetTotal:
    def test_standard_reduction(self):
        assert calculate_net_total(500.0, 50.0) == pytest.approx(450.0)

    def test_no_discount(self):
        assert calculate_net_total(150.0, 0.0) == pytest.approx(150.0)

    def test_full_discount(self):
        assert calculate_net_total(100.0, 100.0) == pytest.approx(0.0)

    def test_raises_for_negative_gross_total(self):
        with pytest.raises(ValueError, match="negative"):
            calculate_net_total(-10.0, 0.0)

    def test_raises_when_discount_exceeds_gross(self):
        with pytest.raises(ValueError, match="cannot exceed"):
            calculate_net_total(100.0, 150.0)


# ------------------------------------------------------------------ #
#  format_summary                                                      #
# ------------------------------------------------------------------ #

class TestFormatSummary:
    def _make_summary(self, name="Alice", gross=500.0, disc_amt=50.0, disc_pct=10, net=450.0):
        return format_summary(name, gross, disc_amt, disc_pct, net)

    def test_contains_customer_name(self):
        assert "Alice" in self._make_summary(name="Alice")

    def test_contains_gross_total(self):
        assert "500.00" in self._make_summary(gross=500.0)

    def test_contains_discount_amount(self):
        assert "50.00" in self._make_summary(disc_amt=50.0)

    def test_contains_discount_percentage(self):
        assert "10%" in self._make_summary(disc_pct=10)

    def test_contains_net_total(self):
        assert "450.00" in self._make_summary(net=450.0)

    def test_strips_whitespace_from_name(self):
        result = format_summary("  Bob  ", 100.0, 0.0, 0, 100.0)
        assert "Bob" in result
        assert "  Bob  " not in result

    def test_raises_for_empty_name(self):
        with pytest.raises(ValueError, match="empty"):
            format_summary("", 100.0, 0.0, 0, 100.0)

    def test_raises_for_whitespace_only_name(self):
        with pytest.raises(ValueError, match="empty"):
            format_summary("   ", 100.0, 0.0, 0, 100.0)
