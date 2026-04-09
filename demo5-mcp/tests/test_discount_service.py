import pytest
from discounts.interfaces import DiscountRequest, DiscountType, TieredTier
from discounts.discount_service import DiscountService
from errors import ValidationError, DiscountError

service = DiscountService()


# ── PERCENTAGE ─────────────────────────────────────────────────────────────

def test_percentage_discount_basic():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=100.0,
        quantity=1,
        percent=10.0
    )
    assert service.calculate(req) == 90.0

def test_percentage_discount_multiple_quantity():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=50.0,
        quantity=3,
        percent=20.0
    )
    assert service.calculate(req) == 120.0  # (50 * 3) * 0.80

def test_percentage_over_100_raises_error():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=100.0,
        quantity=1,
        percent=110.0
    )
    with pytest.raises(DiscountError):
        service.calculate(req)


# ── FIXED ──────────────────────────────────────────────────────────────────

def test_fixed_discount_basic():
    req = DiscountRequest(
        discount_type=DiscountType.FIXED,
        original_price=100.0,
        quantity=2,
        fixed_amount=15.0
    )
    assert service.calculate(req) == 185.0  # (100 * 2) - 15

def test_fixed_discount_exceeds_price_raises_error():
    req = DiscountRequest(
        discount_type=DiscountType.FIXED,
        original_price=10.0,
        quantity=1,
        fixed_amount=50.0
    )
    with pytest.raises(DiscountError):
        service.calculate(req)


# ── BUY_X_GET_Y ────────────────────────────────────────────────────────────

def test_buy_x_get_y_basic():
    # Buy 2 get 1 free, quantity=3 → pay for 2
    req = DiscountRequest(
        discount_type=DiscountType.BUY_X_GET_Y,
        original_price=30.0,
        quantity=3,
        buy_x=2,
        get_y=1
    )
    assert service.calculate(req) == 60.0  # pay for 2 units

def test_buy_x_get_y_multiple_cycles():
    # Buy 2 get 1 free, quantity=6 → pay for 4
    req = DiscountRequest(
        discount_type=DiscountType.BUY_X_GET_Y,
        original_price=20.0,
        quantity=6,
        buy_x=2,
        get_y=1
    )
    assert service.calculate(req) == 80.0  # pay for 4 units


# ── TIERED ─────────────────────────────────────────────────────────────────

def test_tiered_below_threshold_no_discount():
    req = DiscountRequest(
        discount_type=DiscountType.TIERED,
        original_price=10.0,
        quantity=3,
        tiers=[
            TieredTier(min_quantity=5, discount_percent=5.0),
            TieredTier(min_quantity=10, discount_percent=10.0),
        ]
    )
    assert service.calculate(req) == 30.0  # no discount

def test_tiered_mid_threshold():
    req = DiscountRequest(
        discount_type=DiscountType.TIERED,
        original_price=10.0,
        quantity=7,
        tiers=[
            TieredTier(min_quantity=5, discount_percent=5.0),
            TieredTier(min_quantity=10, discount_percent=10.0),
        ]
    )
    assert service.calculate(req) == 66.5  # 70 * 0.95

def test_tiered_highest_threshold():
    req = DiscountRequest(
        discount_type=DiscountType.TIERED,
        original_price=10.0,
        quantity=15,
        tiers=[
            TieredTier(min_quantity=5, discount_percent=5.0),
            TieredTier(min_quantity=10, discount_percent=10.0),
        ]
    )
    assert service.calculate(req) == 135.0  # 150 * 0.90


# ── VALIDATION ─────────────────────────────────────────────────────────────

def test_negative_price_raises_validation_error():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=-10.0,
        quantity=1,
        percent=10.0
    )
    with pytest.raises(ValidationError):
        service.calculate(req)

def test_zero_quantity_raises_validation_error():
    req = DiscountRequest(
        discount_type=DiscountType.PERCENTAGE,
        original_price=100.0,
        quantity=0,
        percent=10.0
    )
    with pytest.raises(ValidationError):
        service.calculate(req)
