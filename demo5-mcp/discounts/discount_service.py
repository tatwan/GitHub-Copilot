import math
from discounts.interfaces import IDiscountService, DiscountRequest, DiscountType
from errors import ValidationError, DiscountError


class DiscountService(IDiscountService):
    """Concrete implementation of IDiscountService."""

    def calculate(self, request: DiscountRequest) -> float:
        """Calculate the final price after applying the discount."""
        self._validate(request)

        if request.discount_type == DiscountType.PERCENTAGE:
            return self._apply_percentage(request)
        elif request.discount_type == DiscountType.FIXED:
            return self._apply_fixed(request)
        elif request.discount_type == DiscountType.BUY_X_GET_Y:
            return self._apply_buy_x_get_y(request)
        elif request.discount_type == DiscountType.TIERED:
            return self._apply_tiered(request)

    def _validate(self, request: DiscountRequest) -> None:
        if request.original_price <= 0:
            raise ValidationError("original_price must be greater than 0")
        if request.quantity <= 0:
            raise ValidationError("quantity must be greater than 0")

    def _apply_percent_reduction(self, total: float, percent: float) -> float:
        """Shared helper: apply a percentage reduction to a total."""
        return round(total * (1 - percent / 100), 2)

    def _apply_percentage(self, request: DiscountRequest) -> float:
        if request.percent is None or request.percent > 100:
            raise DiscountError("percent must be between 0 and 100")
        total = request.original_price * request.quantity
        return self._apply_percent_reduction(total, request.percent)

    def _apply_fixed(self, request: DiscountRequest) -> float:
        total = request.original_price * request.quantity
        if request.fixed_amount is None or request.fixed_amount > total:
            raise DiscountError("fixed_amount cannot exceed total price")
        return round(total - request.fixed_amount, 2)

    def _apply_buy_x_get_y(self, request: DiscountRequest) -> float:
        cycle = request.buy_x + request.get_y
        full_cycles = math.floor(request.quantity / cycle)
        remainder = request.quantity % cycle
        paid_units = (full_cycles * request.buy_x) + min(remainder, request.buy_x)
        return round(paid_units * request.original_price, 2)

    def _apply_tiered(self, request: DiscountRequest) -> float:
        total = request.original_price * request.quantity
        if not request.tiers:
            return round(total, 2)
        sorted_tiers = sorted(request.tiers, key=lambda t: t.min_quantity, reverse=True)
        for tier in sorted_tiers:
            if request.quantity >= tier.min_quantity:
                return self._apply_percent_reduction(total, tier.discount_percent)
        return round(total, 2)
