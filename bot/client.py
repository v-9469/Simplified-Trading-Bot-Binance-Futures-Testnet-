"""
Binance Futures Testnet API client wrapper.
Handles authentication, connection, and low-level API operations.
Uses python-binance library.
"""
import os
from typing import Dict, Any, Optional
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceRequestException
from dotenv import load_dotenv
from .logging_config import logger


class BinanceClient:
    """
    Wrapper for Binance USDT-M Futures API.
    Handles authentication and API requests to Binance testnet.
    """

    def __init__(self, testnet: bool = True):
        """
        Initialize Binance client.

        Args:
            testnet: Use testnet if True, mainnet if False (default: True)
        """
        load_dotenv()

        self.api_key = os.getenv("BINANCE_API_KEY")
        self.api_secret = os.getenv("BINANCE_API_SECRET")

        if not self.api_key or not self.api_secret:
            raise ValueError(
                "BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file"
            )

        self.testnet = testnet

        # Initialize python-binance Client
        self.client = Client(
            api_key=self.api_key,
            api_secret=self.api_secret,
            testnet=testnet
        )

        logger.info(f"Binance client initialized (testnet={testnet})")

    def get_exchange_info(self, symbol: str) -> Dict[str, Any]:
        """
        Get exchange info for a specific symbol.

        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)

        Returns:
            Exchange info dictionary with symbol details

        Raises:
            BinanceAPIException: If API call fails
        """
        try:
            # Get futures exchange info
            exchange_info = self.client.futures_exchange_info()

            # Find the symbol
            for s in exchange_info.get('symbols', []):
                if s['symbol'] == symbol:
                    logger.debug(f"Exchange info retrieved for {symbol}")
                    return s

            raise ValueError(f"Symbol {symbol} not found on Binance Futures")
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error(f"Failed to get exchange info for {symbol}: {e}")
            raise

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Create an order on Binance Futures.

        Args:
            symbol: Trading pair symbol (e.g., BTCUSDT)
            side: BUY or SELL
            order_type: MARKET or LIMIT
            quantity: Order quantity
            price: Price (required for LIMIT orders)
            **kwargs: Additional order parameters

        Returns:
            Order response dictionary

        Raises:
            BinanceAPIException: If API call fails
            ValueError: If parameters are invalid
        """
        try:
            order_params = {
                "symbol": symbol,
                "side": side,
                "type": order_type,
                "quantity": quantity,
            }

            # Add price for LIMIT orders
            if order_type == "LIMIT":
                if price is None:
                    raise ValueError("Price is required for LIMIT orders")
                order_params["price"] = price
                order_params["timeInForce"] = "GTC"

            order_params.update(kwargs)

            logger.debug(f"Creating order: {order_params}")

            # Use futures_create_order for USDT-M Futures
            response = self.client.futures_create_order(**order_params)

            logger.info(
                f"Order created successfully: {symbol} {side} {quantity} @ {price if price else 'market'}"
            )
            return response
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error(f"Failed to create order: {e}")
            raise

    def get_account_info(self) -> Dict[str, Any]:
        """
        Get account information.

        Returns:
            Account info dictionary

        Raises:
            BinanceAPIException: If API call fails
        """
        try:
            account_info = self.client.futures_account()
            logger.debug("Account info retrieved")
            return account_info
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error(f"Failed to get account info: {e}")
            raise

    def get_position_info(self, symbol: str = None) -> list:
        """
        Get position information.

        Args:
            symbol: Optional symbol to filter positions

        Returns:
            List of position dictionaries

        Raises:
            BinanceAPIException: If API call fails
        """
        try:
            positions = self.client.futures_position_information(symbol=symbol)
            logger.debug(f"Position info retrieved for {symbol if symbol else 'all'}")
            return positions
        except (BinanceAPIException, BinanceRequestException) as e:
            logger.error(f"Failed to get position info: {e}")
            raise
