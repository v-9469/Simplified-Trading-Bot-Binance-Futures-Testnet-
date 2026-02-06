"""
High-level order placement logic.
Composes client operations with validation and response formatting.
"""
from typing import Dict, Any
from .client import BinanceClient
from .validators import validate_order_input
from .logging_config import logger


def place_order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float = None,
    testnet: bool = True
) -> Dict[str, Any]:
    """
    Place an order on Binance Futures.

    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT)
        side: BUY or SELL
        order_type: MARKET or LIMIT
        quantity: Order quantity
        price: Price (required for LIMIT orders)
        testnet: Use testnet if True (default: True)

    Returns:
        Formatted order response dictionary

    Raises:
        ValueError: If validation fails
        Exception: If API call fails
    """
    logger.info(f"Place order request: {symbol} {side} {quantity} {order_type}")

    # Validate input
    try:
        validated_order = validate_order_input(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price
        )
    except ValueError as e:
        logger.error(f"Input validation failed: {e}")
        raise

    # Create client and place order
    try:
        client = BinanceClient(testnet=testnet)

        # Get exchange info to validate symbol
        try:
            client.get_exchange_info(symbol)
        except ValueError as e:
            logger.error(f"Symbol validation failed: {e}")
            raise

        # Create the order
        response = client.create_order(
            symbol=validated_order.symbol,
            side=validated_order.side,
            order_type=validated_order.order_type,
            quantity=validated_order.quantity,
            price=validated_order.price
        )

        # Format and log response
        formatted_response = _format_order_response(response)
        logger.info(f"Order placed successfully: {formatted_response}")

        return formatted_response

    except Exception as e:
        logger.error(f"Order placement failed: {type(e).__name__}: {e}")
        raise


def _format_order_response(response: Dict[str, Any]) -> Dict[str, Any]:
    """
    Format the raw API response into a clean order summary.

    Args:
        response: Raw order response from Binance API

    Returns:
        Formatted order dictionary with key fields
    """
    return {
        "orderId": response.get("orderId"),
        "symbol": response.get("symbol"),
        "side": response.get("side"),
        "type": response.get("type"),
        "status": response.get("status"),
        "origQty": float(response.get("origQty", 0)),
        "executedQty": float(response.get("executedQty", 0)),
        "avgPrice": float(response.get("avgPrice", 0)) if response.get("avgPrice") else 0,
        "price": float(response.get("price", 0)) if response.get("price") else None,
        "timeInForce": response.get("timeInForce"),
        "updateTime": response.get("updateTime"),
        "raw_response": response  # Keep raw response for debugging
    }
