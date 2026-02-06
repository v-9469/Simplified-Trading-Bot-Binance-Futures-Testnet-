"""
Input validation for trading bot orders.
Uses Pydantic for robust validation of order parameters.
"""
from enum import Enum
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from .logging_config import logger


class OrderSide(str, Enum):
    """Valid order sides"""
    BUY = "BUY"
    SELL = "SELL"


class OrderType(str, Enum):
    """Valid order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"


class OrderRequest(BaseModel):
    """
    Validated order request model.
    Ensures all required fields are present and correctly formatted.
    """
    symbol: str = Field(..., description="Trading pair (e.g., BTCUSDT)")
    side: OrderSide = Field(..., description="BUY or SELL")
    order_type: OrderType = Field(..., description="MARKET or LIMIT")
    quantity: float = Field(..., gt=0, description="Order quantity")
    price: Optional[float] = Field(None, gt=0, description="Price (required for LIMIT orders)")

    @field_validator('symbol')
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        """Validate symbol format"""
        v = v.upper().strip()
        if not v:
            raise ValueError("Symbol cannot be empty")
        if len(v) < 6:  # Minimum: e.g., "BTCUSDT"
            raise ValueError("Symbol format invalid (e.g., BTCUSDT)")
        return v

    @field_validator('quantity')
    @classmethod
    def validate_quantity(cls, v: float) -> float:
        """Validate quantity is positive"""
        if v <= 0:
            raise ValueError("Quantity must be greater than 0")
        return v

    @field_validator('price')
    @classmethod
    def validate_price(cls, v: Optional[float], info) -> Optional[float]:
        """Validate price (required for LIMIT orders)"""
        order_type = info.data.get('order_type')

        if order_type == OrderType.LIMIT and (v is None or v <= 0):
            raise ValueError("Price is required and must be greater than 0 for LIMIT orders")

        if v is not None and v <= 0:
            raise ValueError("Price must be greater than 0")

        return v

    class Config:
        use_enum_values = True


def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None
) -> OrderRequest:
    """
    Validate order input parameters and return a validated OrderRequest.

    Args:
        symbol: Trading pair symbol
        side: BUY or SELL
        order_type: MARKET or LIMIT
        quantity: Order quantity
        price: Order price (required for LIMIT)

    Returns:
        Validated OrderRequest object

    Raises:
        ValueError: If validation fails
    """
    try:
        order = OrderRequest(
            symbol=symbol,
            side=OrderSide(side.upper()),
            order_type=OrderType(order_type.upper()),
            quantity=quantity,
            price=price
        )
        logger.debug(f"Order validation successful: {order}")
        return order
    except ValueError as e:
        logger.error(f"Order validation failed: {e}")
        raise
