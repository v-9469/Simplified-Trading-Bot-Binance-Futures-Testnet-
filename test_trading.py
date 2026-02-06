"""
Comprehensive test suite for the Binance Futures Testnet Trading Bot.
Tests validators, client, and order placement functionality.

Run with: pytest test_trading.py -v
"""
import pytest
from unittest.mock import patch, MagicMock
from pydantic import ValidationError

# Import modules to test
from bot.validators import (
    OrderSide,
    OrderType,
    OrderRequest,
    validate_order_input
)
from bot.client import BinanceClient
from bot.orders import place_order, _format_order_response


# ============================================================================
# VALIDATOR TESTS
# ============================================================================

class TestOrderSide:
    """Test OrderSide enum"""

    def test_buy_side(self):
        """Test BUY side is valid"""
        assert OrderSide.BUY == "BUY"
        assert OrderSide.BUY.value == "BUY"

    def test_sell_side(self):
        """Test SELL side is valid"""
        assert OrderSide.SELL == "SELL"
        assert OrderSide.SELL.value == "SELL"

    def test_invalid_side(self):
        """Test invalid side raises error"""
        with pytest.raises(ValueError):
            OrderSide("INVALID")


class TestOrderType:
    """Test OrderType enum"""

    def test_market_type(self):
        """Test MARKET type is valid"""
        assert OrderType.MARKET == "MARKET"
        assert OrderType.MARKET.value == "MARKET"

    def test_limit_type(self):
        """Test LIMIT type is valid"""
        assert OrderType.LIMIT == "LIMIT"
        assert OrderType.LIMIT.value == "LIMIT"

    def test_invalid_type(self):
        """Test invalid type raises error"""
        with pytest.raises(ValueError):
            OrderType("STOP_LOSS")


class TestOrderRequest:
    """Test OrderRequest Pydantic model"""

    def test_valid_market_order(self):
        """Test creating a valid market order"""
        order = OrderRequest(
            symbol="BTCUSDT",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=0.001
        )
        assert order.symbol == "BTCUSDT"
        assert order.side == OrderSide.BUY
        assert order.order_type == OrderType.MARKET
        assert order.quantity == 0.001
        assert order.price is None

    def test_valid_limit_order(self):
        """Test creating a valid limit order"""
        order = OrderRequest(
            symbol="ETHUSDT",
            side=OrderSide.SELL,
            order_type=OrderType.LIMIT,
            quantity=1.5,
            price=2000.0
        )
        assert order.symbol == "ETHUSDT"
        assert order.side == OrderSide.SELL
        assert order.order_type == OrderType.LIMIT
        assert order.quantity == 1.5
        assert order.price == 2000.0

    def test_symbol_uppercase_conversion(self):
        """Test symbol is converted to uppercase"""
        order = OrderRequest(
            symbol="btcusdt",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=0.001
        )
        assert order.symbol == "BTCUSDT"

    def test_symbol_whitespace_stripped(self):
        """Test symbol whitespace is stripped"""
        order = OrderRequest(
            symbol="  BTCUSDT  ",
            side=OrderSide.BUY,
            order_type=OrderType.MARKET,
            quantity=0.001
        )
        assert order.symbol == "BTCUSDT"

    def test_empty_symbol_raises_error(self):
        """Test empty symbol raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="",
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=0.001
            )
        assert "Symbol cannot be empty" in str(exc_info.value)

    def test_short_symbol_raises_error(self):
        """Test too short symbol raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="BTC",
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=0.001
            )
        assert "Symbol format invalid" in str(exc_info.value)

    def test_zero_quantity_raises_error(self):
        """Test zero quantity raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="BTCUSDT",
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=0
            )
        assert "greater than 0" in str(exc_info.value).lower()

    def test_negative_quantity_raises_error(self):
        """Test negative quantity raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="BTCUSDT",
                side=OrderSide.BUY,
                order_type=OrderType.MARKET,
                quantity=-1.0
            )
        assert "greater than 0" in str(exc_info.value).lower()

    def test_limit_order_without_price_raises_error(self):
        """Test limit order without price raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="BTCUSDT",
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=0.001,
                price=None
            )
        assert "Price is required" in str(exc_info.value)

    def test_limit_order_with_zero_price_raises_error(self):
        """Test limit order with zero price raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="BTCUSDT",
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=0.001,
                price=0
            )
        assert "greater than 0" in str(exc_info.value).lower()

    def test_negative_price_raises_error(self):
        """Test negative price raises validation error"""
        with pytest.raises(ValidationError) as exc_info:
            OrderRequest(
                symbol="BTCUSDT",
                side=OrderSide.BUY,
                order_type=OrderType.LIMIT,
                quantity=0.001,
                price=-100.0
            )
        assert "greater than 0" in str(exc_info.value).lower()


class TestValidateOrderInput:
    """Test validate_order_input function"""

    def test_valid_market_buy(self):
        """Test validating a market buy order"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001
        )
        assert order.symbol == "BTCUSDT"
        assert order.side == "BUY"
        assert order.order_type == "MARKET"
        assert order.quantity == 0.001

    def test_valid_market_sell(self):
        """Test validating a market sell order"""
        order = validate_order_input(
            symbol="ETHUSDT",
            side="SELL",
            order_type="MARKET",
            quantity=2.0
        )
        assert order.symbol == "ETHUSDT"
        assert order.side == "SELL"
        assert order.order_type == "MARKET"

    def test_valid_limit_buy(self):
        """Test validating a limit buy order"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=0.01,
            price=50000.0
        )
        assert order.price == 50000.0

    def test_valid_limit_sell(self):
        """Test validating a limit sell order"""
        order = validate_order_input(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=1.0,
            price=3000.0
        )
        assert order.order_type == "LIMIT"
        assert order.price == 3000.0

    def test_lowercase_side_conversion(self):
        """Test lowercase side is converted to uppercase"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="buy",
            order_type="market",
            quantity=0.001
        )
        assert order.side == "BUY"
        assert order.order_type == "MARKET"

    def test_invalid_side_raises_error(self):
        """Test invalid side raises ValueError"""
        with pytest.raises(ValueError):
            validate_order_input(
                symbol="BTCUSDT",
                side="HOLD",
                order_type="MARKET",
                quantity=0.001
            )

    def test_invalid_order_type_raises_error(self):
        """Test invalid order type raises ValueError"""
        with pytest.raises(ValueError):
            validate_order_input(
                symbol="BTCUSDT",
                side="BUY",
                order_type="STOP_LIMIT",
                quantity=0.001
            )


# ============================================================================
# CLIENT TESTS
# ============================================================================

class TestBinanceClient:
    """Test BinanceClient class"""

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_client_initialization_testnet(self, mock_client):
        """Test client initializes in testnet mode"""
        client = BinanceClient(testnet=True)
        assert client.testnet is True
        mock_client.assert_called_once_with(
            api_key='test_api_key',
            api_secret='test_api_secret',
            testnet=True
        )

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_client_initialization_mainnet(self, mock_client):
        """Test client initializes in mainnet mode"""
        client = BinanceClient(testnet=False)
        assert client.testnet is False
        mock_client.assert_called_once_with(
            api_key='test_api_key',
            api_secret='test_api_secret',
            testnet=False
        )

    @patch('bot.client.load_dotenv')
    @patch.dict('os.environ', {}, clear=True)
    def test_client_missing_credentials_raises_error(self, mock_load_dotenv):
        """Test client raises error when credentials are missing"""
        with pytest.raises(ValueError) as exc_info:
            BinanceClient()
        assert "BINANCE_API_KEY" in str(exc_info.value)

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_get_exchange_info_success(self, mock_client_class):
        """Test get_exchange_info returns correct symbol info"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_exchange_info.return_value = {
            'symbols': [
                {'symbol': 'BTCUSDT', 'status': 'TRADING'},
                {'symbol': 'ETHUSDT', 'status': 'TRADING'}
            ]
        }

        client = BinanceClient()
        result = client.get_exchange_info("BTCUSDT")

        assert result['symbol'] == 'BTCUSDT'
        mock_client.futures_exchange_info.assert_called_once()

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_get_exchange_info_symbol_not_found(self, mock_client_class):
        """Test get_exchange_info raises error for invalid symbol"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_exchange_info.return_value = {
            'symbols': [{'symbol': 'BTCUSDT', 'status': 'TRADING'}]
        }

        client = BinanceClient()
        with pytest.raises(ValueError) as exc_info:
            client.get_exchange_info("INVALIDPAIR")
        assert "not found" in str(exc_info.value)

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_create_market_order(self, mock_client_class):
        """Test creating a market order"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_create_order.return_value = {
            'orderId': 12345,
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'type': 'MARKET',
            'status': 'FILLED'
        }

        client = BinanceClient()
        result = client.create_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001
        )

        assert result['orderId'] == 12345
        mock_client.futures_create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="BUY",
            type="MARKET",
            quantity=0.001
        )

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_create_limit_order(self, mock_client_class):
        """Test creating a limit order"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_create_order.return_value = {
            'orderId': 12346,
            'symbol': 'BTCUSDT',
            'side': 'SELL',
            'type': 'LIMIT',
            'status': 'NEW'
        }

        client = BinanceClient()
        result = client.create_order(
            symbol="BTCUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=0.001,
            price=50000.0
        )

        assert result['orderId'] == 12346
        mock_client.futures_create_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="SELL",
            type="LIMIT",
            quantity=0.001,
            price=50000.0,
            timeInForce="GTC"
        )

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_create_limit_order_without_price_raises_error(self, mock_client_class):
        """Test creating limit order without price raises error"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client

        client = BinanceClient()
        with pytest.raises(ValueError) as exc_info:
            client.create_order(
                symbol="BTCUSDT",
                side="BUY",
                order_type="LIMIT",
                quantity=0.001
            )
        assert "Price is required" in str(exc_info.value)

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_get_account_info(self, mock_client_class):
        """Test getting account information"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_account.return_value = {
            'totalWalletBalance': '1000.00',
            'availableBalance': '950.00'
        }

        client = BinanceClient()
        result = client.get_account_info()

        assert result['totalWalletBalance'] == '1000.00'
        mock_client.futures_account.assert_called_once()

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_get_position_info(self, mock_client_class):
        """Test getting position information"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_position_information.return_value = [
            {'symbol': 'BTCUSDT', 'positionAmt': '0.001'}
        ]

        client = BinanceClient()
        result = client.get_position_info(symbol="BTCUSDT")

        assert len(result) == 1
        assert result[0]['symbol'] == 'BTCUSDT'
        mock_client.futures_position_information.assert_called_once_with(symbol="BTCUSDT")

    @patch.dict('os.environ', {
        'BINANCE_API_KEY': 'test_api_key',
        'BINANCE_API_SECRET': 'test_api_secret'
    })
    @patch('bot.client.Client')
    def test_get_all_positions(self, mock_client_class):
        """Test getting all positions (no symbol filter)"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.futures_position_information.return_value = [
            {'symbol': 'BTCUSDT', 'positionAmt': '0.001'},
            {'symbol': 'ETHUSDT', 'positionAmt': '0.5'}
        ]

        client = BinanceClient()
        result = client.get_position_info()

        assert len(result) == 2
        mock_client.futures_position_information.assert_called_once_with(symbol=None)


# ============================================================================
# ORDER TESTS
# ============================================================================

class TestFormatOrderResponse:
    """Test _format_order_response helper function"""

    def test_format_complete_response(self):
        """Test formatting a complete order response"""
        raw_response = {
            'orderId': 12345,
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'type': 'MARKET',
            'status': 'FILLED',
            'origQty': '0.001',
            'executedQty': '0.001',
            'avgPrice': '50000.0',
            'price': '0',
            'timeInForce': 'GTC',
            'updateTime': 1640000000000
        }

        result = _format_order_response(raw_response)

        assert result['orderId'] == 12345
        assert result['symbol'] == 'BTCUSDT'
        assert result['side'] == 'BUY'
        assert result['type'] == 'MARKET'
        assert result['status'] == 'FILLED'
        assert result['origQty'] == 0.001
        assert result['executedQty'] == 0.001
        assert result['avgPrice'] == 50000.0
        assert result['timeInForce'] == 'GTC'
        assert 'raw_response' in result

    def test_format_partial_response(self):
        """Test formatting a partial order response"""
        raw_response = {
            'orderId': 12346,
            'symbol': 'ETHUSDT'
        }

        result = _format_order_response(raw_response)

        assert result['orderId'] == 12346
        assert result['symbol'] == 'ETHUSDT'
        assert result['origQty'] == 0
        assert result['executedQty'] == 0
        assert result['avgPrice'] == 0

    def test_format_limit_order_with_price(self):
        """Test formatting limit order includes price"""
        raw_response = {
            'orderId': 12347,
            'symbol': 'BTCUSDT',
            'type': 'LIMIT',
            'price': '50000.0',
            'origQty': '0.01',
            'executedQty': '0'
        }

        result = _format_order_response(raw_response)

        assert result['price'] == 50000.0


class TestPlaceOrder:
    """Test place_order function"""

    @patch('bot.orders.BinanceClient')
    def test_place_market_buy_order(self, mock_client_class):
        """Test placing a market buy order"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'BTCUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 12345,
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'type': 'MARKET',
            'status': 'FILLED',
            'origQty': '0.001',
            'executedQty': '0.001',
            'avgPrice': '50000.0'
        }

        result = place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001
        )

        assert result['orderId'] == 12345
        assert result['status'] == 'FILLED'
        mock_client.create_order.assert_called_once()

    @patch('bot.orders.BinanceClient')
    def test_place_market_sell_order(self, mock_client_class):
        """Test placing a market sell order"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'ETHUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 12346,
            'symbol': 'ETHUSDT',
            'side': 'SELL',
            'type': 'MARKET',
            'status': 'FILLED',
            'origQty': '1.0',
            'executedQty': '1.0'
        }

        result = place_order(
            symbol="ETHUSDT",
            side="SELL",
            order_type="MARKET",
            quantity=1.0
        )

        assert result['symbol'] == 'ETHUSDT'
        assert result['side'] == 'SELL'

    @patch('bot.orders.BinanceClient')
    def test_place_limit_buy_order(self, mock_client_class):
        """Test placing a limit buy order"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'BTCUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 12347,
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'type': 'LIMIT',
            'status': 'NEW',
            'origQty': '0.01',
            'executedQty': '0',
            'price': '45000.0'
        }

        result = place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=0.01,
            price=45000.0
        )

        assert result['type'] == 'LIMIT'
        assert result['price'] == 45000.0
        assert result['status'] == 'NEW'

    @patch('bot.orders.BinanceClient')
    def test_place_limit_sell_order(self, mock_client_class):
        """Test placing a limit sell order"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'ETHUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 12348,
            'symbol': 'ETHUSDT',
            'side': 'SELL',
            'type': 'LIMIT',
            'status': 'NEW',
            'origQty': '2.0',
            'price': '3500.0'
        }

        result = place_order(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=2.0,
            price=3500.0
        )

        assert result['side'] == 'SELL'
        assert result['price'] == 3500.0

    def test_place_order_invalid_symbol_raises_error(self):
        """Test placing order with invalid symbol raises error"""
        with pytest.raises(ValueError):
            place_order(
                symbol="BTC",  # Too short
                side="BUY",
                order_type="MARKET",
                quantity=0.001
            )

    def test_place_order_invalid_side_raises_error(self):
        """Test placing order with invalid side raises error"""
        with pytest.raises(ValueError):
            place_order(
                symbol="BTCUSDT",
                side="HOLD",
                order_type="MARKET",
                quantity=0.001
            )

    def test_place_order_invalid_quantity_raises_error(self):
        """Test placing order with invalid quantity raises error"""
        with pytest.raises(ValueError):
            place_order(
                symbol="BTCUSDT",
                side="BUY",
                order_type="MARKET",
                quantity=-1.0
            )

    def test_place_limit_order_without_price_raises_error(self):
        """Test placing limit order without price raises error"""
        with pytest.raises(ValueError):
            place_order(
                symbol="BTCUSDT",
                side="BUY",
                order_type="LIMIT",
                quantity=0.001
            )

    @patch('bot.orders.BinanceClient')
    def test_place_order_symbol_not_found(self, mock_client_class):
        """Test placing order with unknown symbol raises error"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.side_effect = ValueError("Symbol FAKECOIN not found")

        with pytest.raises(ValueError) as exc_info:
            place_order(
                symbol="FAKECOIN",
                side="BUY",
                order_type="MARKET",
                quantity=1.0
            )
        assert "not found" in str(exc_info.value)

    @patch('bot.orders.BinanceClient')
    def test_place_order_api_error(self, mock_client_class):
        """Test placing order handles API errors"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'BTCUSDT'}
        mock_client.create_order.side_effect = Exception("API Error")

        with pytest.raises(Exception) as exc_info:
            place_order(
                symbol="BTCUSDT",
                side="BUY",
                order_type="MARKET",
                quantity=0.001
            )
        assert "API Error" in str(exc_info.value)

    @patch('bot.orders.BinanceClient')
    def test_place_order_uses_testnet_by_default(self, mock_client_class):
        """Test placing order uses testnet by default"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'BTCUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 1,
            'symbol': 'BTCUSDT'
        }

        place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001
        )

        mock_client_class.assert_called_once_with(testnet=True)

    @patch('bot.orders.BinanceClient')
    def test_place_order_mainnet(self, mock_client_class):
        """Test placing order on mainnet"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'BTCUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 1,
            'symbol': 'BTCUSDT'
        }

        place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001,
            testnet=False
        )

        mock_client_class.assert_called_once_with(testnet=False)


# ============================================================================
# INTEGRATION TESTS (with mocked API)
# ============================================================================

class TestIntegrationOrderFlow:
    """Integration tests for the complete order flow"""

    @patch('bot.orders.BinanceClient')
    def test_full_market_order_flow(self, mock_client_class):
        """Test complete market order flow from validation to response"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {
            'symbol': 'BTCUSDT',
            'status': 'TRADING',
            'filters': []
        }
        mock_client.create_order.return_value = {
            'orderId': 99999,
            'symbol': 'BTCUSDT',
            'side': 'BUY',
            'type': 'MARKET',
            'status': 'FILLED',
            'origQty': '0.001',
            'executedQty': '0.001',
            'avgPrice': '52345.67',
            'timeInForce': 'GTC',
            'updateTime': 1640000000000
        }

        # Execute full order flow
        result = place_order(
            symbol="btcusdt",  # lowercase to test conversion
            side="buy",         # lowercase to test conversion
            order_type="market",
            quantity=0.001
        )

        # Verify response
        assert result['orderId'] == 99999
        assert result['symbol'] == 'BTCUSDT'
        assert result['side'] == 'BUY'
        assert result['type'] == 'MARKET'
        assert result['status'] == 'FILLED'
        assert result['origQty'] == 0.001
        assert result['executedQty'] == 0.001
        assert result['avgPrice'] == 52345.67

    @patch('bot.orders.BinanceClient')
    def test_full_limit_order_flow(self, mock_client_class):
        """Test complete limit order flow from validation to response"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {
            'symbol': 'ETHUSDT',
            'status': 'TRADING'
        }
        mock_client.create_order.return_value = {
            'orderId': 88888,
            'symbol': 'ETHUSDT',
            'side': 'SELL',
            'type': 'LIMIT',
            'status': 'NEW',
            'origQty': '5.0',
            'executedQty': '0',
            'price': '4000.0',
            'avgPrice': '0',
            'timeInForce': 'GTC'
        }

        result = place_order(
            symbol="ETHUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=5.0,
            price=4000.0
        )

        assert result['orderId'] == 88888
        assert result['type'] == 'LIMIT'
        assert result['status'] == 'NEW'
        assert result['price'] == 4000.0
        assert result['executedQty'] == 0


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def sample_market_order_params():
    """Sample parameters for market order"""
    return {
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'order_type': 'MARKET',
        'quantity': 0.001
    }


@pytest.fixture
def sample_limit_order_params():
    """Sample parameters for limit order"""
    return {
        'symbol': 'ETHUSDT',
        'side': 'SELL',
        'order_type': 'LIMIT',
        'quantity': 1.0,
        'price': 3000.0
    }


@pytest.fixture
def mock_order_response():
    """Sample order API response"""
    return {
        'orderId': 12345,
        'symbol': 'BTCUSDT',
        'side': 'BUY',
        'type': 'MARKET',
        'status': 'FILLED',
        'origQty': '0.001',
        'executedQty': '0.001',
        'avgPrice': '50000.0',
        'price': '0',
        'timeInForce': 'GTC',
        'updateTime': 1640000000000
    }


class TestWithFixtures:
    """Tests using fixtures"""

    def test_validate_market_order_with_fixture(self, sample_market_order_params):
        """Test market order validation using fixture"""
        order = validate_order_input(**sample_market_order_params)
        assert order.symbol == sample_market_order_params['symbol']
        assert order.quantity == sample_market_order_params['quantity']

    def test_validate_limit_order_with_fixture(self, sample_limit_order_params):
        """Test limit order validation using fixture"""
        order = validate_order_input(**sample_limit_order_params)
        assert order.price == sample_limit_order_params['price']

    def test_format_response_with_fixture(self, mock_order_response):
        """Test response formatting using fixture"""
        result = _format_order_response(mock_order_response)
        assert result['orderId'] == mock_order_response['orderId']


# ============================================================================
# EDGE CASES
# ============================================================================

class TestEdgeCases:
    """Test edge cases and boundary conditions"""

    def test_very_small_quantity(self):
        """Test order with very small quantity"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.00001
        )
        assert order.quantity == 0.00001

    def test_very_large_quantity(self):
        """Test order with very large quantity"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=1000000.0
        )
        assert order.quantity == 1000000.0

    def test_very_high_price(self):
        """Test limit order with very high price"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=0.001,
            price=1000000.0
        )
        assert order.price == 1000000.0

    def test_very_low_price(self):
        """Test limit order with very low price"""
        order = validate_order_input(
            symbol="BTCUSDT",
            side="BUY",
            order_type="LIMIT",
            quantity=0.001,
            price=0.00001
        )
        assert order.price == 0.00001

    def test_mixed_case_symbol(self):
        """Test symbol with mixed case"""
        order = validate_order_input(
            symbol="BtCuSdT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001
        )
        assert order.symbol == "BTCUSDT"

    def test_symbol_with_spaces(self):
        """Test symbol with leading/trailing spaces"""
        order = validate_order_input(
            symbol="   BTCUSDT   ",
            side="BUY",
            order_type="MARKET",
            quantity=0.001
        )
        assert order.symbol == "BTCUSDT"

    @patch('bot.orders.BinanceClient')
    def test_order_with_decimal_precision(self, mock_client_class):
        """Test order with high decimal precision"""
        mock_client = MagicMock()
        mock_client_class.return_value = mock_client
        mock_client.get_exchange_info.return_value = {'symbol': 'BTCUSDT'}
        mock_client.create_order.return_value = {
            'orderId': 1,
            'symbol': 'BTCUSDT',
            'origQty': '0.00123456',
            'executedQty': '0.00123456'
        }

        result = place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.00123456
        )

        assert result['origQty'] == 0.00123456


if __name__ == "__main__":
    # Run tests with verbose output
    pytest.main([__file__, "-v"])
