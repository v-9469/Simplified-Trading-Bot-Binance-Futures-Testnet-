# Binance Futures Testnet Trading Bot

A clean, production-ready Python trading bot for placing Market and Limit orders on Binance Futures Testnet (USDT-M Futures).

## Overview

This application provides:
- Market and Limit orders on Binance Futures Testnet
- Structured, reusable code with clean separation of concerns
- Robust error handling and input validation
- Comprehensive logging to files and console
- CLI interface with clear output formatting
- Full BUY/SELL support for both sides

## Setup

### 1. Create Binance Futures Testnet Account

1. Go to https://testnet.binancefuture.com
2. Sign up or log in
3. Navigate to Account, then API Management
4. Create a new API key with the following permissions:
   - Enable Futures
   - Allow trading
   - Restrict to Testnet only (recommended)
5. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the project root with your API credentials:

```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

**Important Security Notes:**
- Never commit `.env` to version control (add to `.gitignore`)
- Use testnet-only API keys for safety
- Consider using restricted IP ranges in Binance settings

## Usage

### Place a Market Order (Buy)

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order (Sell)

```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.5 --price 2000
```

### General Command Format

```
python cli.py --symbol <SYMBOL> --side <BUY|SELL> --type <MARKET|LIMIT> --quantity <QTY> [--price <PRICE>]
```

#### Parameters:

| Parameter | Required | Description | Example |
|-----------|----------|-------------|---------|
| `--symbol` | Yes | Trading pair symbol | `BTCUSDT`, `ETHUSDT` |
| `--side` | Yes | Order side | `BUY` or `SELL` |
| `--type` | Yes | Order type | `MARKET` or `LIMIT` |
| `--quantity` | Yes | Order quantity | `0.001`, `1.5` |
| `--price` | No | Price (required for LIMIT) | `50000`, `2000` |
| `--mainnet` | No | Use mainnet (CAUTION - real funds) | (flag, no value) |

### Examples

#### Market Buy BTC
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

#### Limit Sell ETH at $2000
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1 --price 2000
```

#### Market Sell BNB
```bash
python cli.py --symbol BNBUSDT --side SELL --type MARKET --quantity 0.5
```

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py           # Package initialization
│   ├── client.py             # Binance API client wrapper
│   ├── orders.py             # High-level order placement logic
│   ├── validators.py         # Input validation with Pydantic
│   └── logging_config.py     # Centralized logging setup
├── cli.py                    # CLI entry point
├── main.py                   # Original template (can be removed)
├── requirements.txt          # Python dependencies
├── .env                      # API credentials (not in repo)
├── .gitignore               # Git ignore file
├── README.md                # This file
└── logs/
    └── trading_bot_YYYYMMDD.log  # Application logs

```

## Code Architecture

### Layers

1. **API Client Layer** (`bot/client.py`)
   - Low-level interaction with Binance API
   - Handles authentication and connection
   - Wraps python-binance library

2. **Validation Layer** (`bot/validators.py`)
   - Input validation using Pydantic models
   - Ensures symbol, side, type, quantity, price are correct
   - Provides clear error messages

3. **Order Logic Layer** (`bot/orders.py`)
   - High-level order placement logic
   - Composes client + validation operations
   - Formats responses for consumption

4. **CLI Layer** (`cli.py`)
   - User-facing command-line interface
   - Argument parsing with argparse
   - Formatted output and error handling

### Logging

All operations are logged to:
- **Console**: INFO level and above (errors, successes, warnings)
- **File**: DEBUG level and above (all details for debugging)
  - Location: `logs/trading_bot_YYYYMMDD.log`
  - Rotated daily with backup of last 5 days

Log entries include:
- API request/response details
- Validation results
- Order placement outcomes
- Full error stack traces for debugging

## Error Handling

The bot handles the following error scenarios:

| Scenario | Handling |
|----------|----------|
| Invalid symbol | Validation error + clear message |
| Missing LIMIT price | Validation error + clear message |
| Invalid quantity/price | Validation error + clear message |
| API authentication failure | Error logged + clear message |
| Network connection error | Error logged + clear message |
| Symbol not found on exchange | Error logged + clear message |
| Insufficient balance | API error captured + logged |

## Example Output

### Successful Order

```
======================================================================
ORDER EXECUTION SUMMARY
======================================================================
Order ID:        123456789
Symbol:          BTCUSDT
Side:            BUY
Type:            MARKET
Status:          FILLED
Quantity:        0.001 (Executed: 0.001)
Avg Price:       42500.50
Time in Force:   GTC
======================================================================

Order placed successfully!
  Check logs/trading_bot_20260206.log for detailed information.
```

### Failed Order (Validation)

```
Validation Error: Price is required and must be greater than 0 for LIMIT orders
```

### Failed Order (API)

```
Error: BinanceAPIException
  {"code":-2015,"msg":"Invalid API-key, IP, or permissions for action."}
```

## Important Notes

### Testnet Details

- **Testnet Base URL**: https://testnet.binancefuture.com
- **Testnet provides**: 
  - Free virtual trading with no real funds
  - Same trading rules as mainnet
  - Perfect for testing strategies
- **All orders are USDT-M Futures** (not Coin-M)

### Risk Warnings

**Testnet Safety**:
- Orders on testnet use fake USDT (no real money)
- Safe for testing and learning

**CAUTION - Mainnet** (if using `--mainnet` flag):
- Uses real funds and real cryptocurrency
- Incorrect parameters could result in financial loss
- Always test on testnet first

### Assumptions

1. **Python 3.8+** is installed
2. **Valid Binance Futures Testnet account** with API credentials
3. **API key restricted to testnet only** for safety
4. Orders default to **testnet** (safe by default)
5. Logs are created in `logs/` directory automatically
6. Prices are in USDT (for USDT-M Futures)

## Testing on Testnet

1. Create multiple test orders with different symbols
2. Verify orders appear in your Binance testnet account
3. Check `logs/trading_bot_*.log` for detailed execution logs
4. Test error scenarios (invalid symbols, missing prices, etc.)

### Suggested Test Orders

```bash
# Market Buy Bitcoin
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# Limit Sell Ethereum
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1 --price 2500

# Market Sell Binance Coin
python cli.py --symbol BNBUSDT --side SELL --type MARKET --quantity 0.5

# Limit Buy Bitcoin with higher price (may not fill)
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 100000
```

## Troubleshooting

### Issue: "BINANCE_API_KEY and BINANCE_API_SECRET must be set in .env file"

**Solution**: 
- Create a `.env` file in the project root
- Add `BINANCE_API_KEY=your_key` and `BINANCE_API_SECRET=your_secret`
- Make sure `.env` is in the same directory as `cli.py`

### Issue: "Symbol XXXUSDT not found on Binance Futures"

**Solution**:
- Verify the symbol is correct (e.g., `BTCUSDT` not `BTC`)
- Check that the symbol is tradeable on Binance Futures Testnet
- Visit https://testnet.binancefuture.com to see available symbols

### Issue: "Price is required for LIMIT orders"

**Solution**:
- Add `--price <amount>` to your command
- Example: `python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 40000`

### Issue: "Invalid API-key, IP, or permissions"

**Solution**:
- Verify API key and secret are correct in `.env`
- Check that API key has **Futures trading** enabled
- Check that API key is restricted to **testnet only** (if desired)
- Verify IP allowlist in Binance settings (if configured)



## Dependencies

See `requirements.txt`:
- **python-binance**: Official Binance API wrapper
- **python-dotenv**: Environment variable management
- **pydantic**: Data validation and settings
- **requests**: HTTP library (dependency of binance library)
- **pytest**: Testing framework

## Running Tests

Run the test suite with:

```bash
pytest test_trading.py -v
```

Other useful test commands:

```bash
# Run with short error tracebacks
pytest test_trading.py --tb=short

# Run only tests matching a keyword
pytest test_trading.py -k "market"

# Run a specific test class
pytest test_trading.py::TestPlaceOrder -v
```

**Happy trading!**
