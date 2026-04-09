from abc import ABC, abstractmethod
from enum import Enum
from typing import Optional
from pydantic import BaseModel


class DiscountType(str, Enum):
    PERCENTAGE = "PERCENTAGE"
    FIXED = "FIXED"
    BUY_X_GET_Y = "BUY_X_GET_Y"
    TIERED = "TIERED"


class TieredTier(BaseModel):
    min_quantity: int
    discount_percent: float


class DiscountRequest(BaseModel):
    discount_type: DiscountType
    original_price: float
    quantity: int = 1
    # PERCENTAGE
    percent: Optional[float] = None
    # FIXED
    fixed_amount: Optional[float] = None
    # BUY_X_GET_Y
    buy_x: Optional[int] = None
    get_y: Optional[int] = None
    # TIERED
    tiers: Optional[list[TieredTier]] = None


class IDiscountService(ABC):

    @abstractmethod
    def calculate(self, request: DiscountRequest) -> float:
        """
        Calculate the final price after applying the discount.
        Returns the discounted total price (not the discount amount).
        Raises ValidationError for invalid inputs.
        Raises DiscountError for invalid discount configuration.
        """
        ...
