"""
Command-line interface for the trading bot.
Accepts user input and executes orders.
"""
import argparse
import sys
from bot import place_order, logger


def print_order_summary(order: dict) -> None:
    """
    Print a formatted order summary to console.

    Args:
        order: Formatted order dictionary
    """
    print("\n" + "=" * 70)
    print("ORDER EXECUTION SUMMARY")
    print("=" * 70)
    print(f"Order ID:        {order['orderId']}")
    print(f"Symbol:          {order['symbol']}")
    print(f"Side:            {order['side']}")
    print(f"Type:            {order['type']}")
    print(f"Status:          {order['status']}")
    print(f"Quantity:        {order['origQty']} (Executed: {order['executedQty']})")

    if order['price']:
        print(f"Price (Limit):   {order['price']}")
    if order['avgPrice'] > 0:
        print(f"Avg Price:       {order['avgPrice']}")

    print(f"Time in Force:   {order['timeInForce']}")
    print("=" * 70 + "\n")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Market Buy:   python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  Limit Sell:   python cli.py --symbol ETHUSDT --side SELL --type LIMIT --quantity 1.5 --price 2000
        """
    )

    parser.add_argument(
        "--symbol",
        required=True,
        help="Trading pair symbol (e.g., BTCUSDT, ETHUSDT)"
    )
    parser.add_argument(
        "--side",
        required=True,
        choices=["BUY", "SELL"],
        help="Order side"
    )
    parser.add_argument(
        "--type",
        required=True,
        choices=["MARKET", "LIMIT"],
        help="Order type"
    )
    parser.add_argument(
        "--quantity",
        type=float,
        required=True,
        help="Order quantity"
    )
    parser.add_argument(
        "--price",
        type=float,
        default=None,
        help="Order price (required for LIMIT orders)"
    )
    parser.add_argument(
        "--mainnet",
        action="store_true",
        default=False,
        help="Use mainnet instead of testnet (WARNING: uses real funds!)"
    )

    args = parser.parse_args()

    # Warn if using mainnet
    if args.mainnet:
        print("\n" + "!" * 70)
        print("WARNING: You are about to place an order on MAINNET with REAL FUNDS!")
        print("!" * 70 + "\n")
        response = input("Type 'YES' to confirm: ").strip().upper()
        if response != "YES":
            print("Order cancelled.")
            sys.exit(0)

    # Place order
    try:
        print(f"\nPlacing {args.type} {args.side} order...")

        order = place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.type,
            quantity=args.quantity,
            price=args.price,
            testnet=not args.mainnet
        )

        # Print formatted summary
        print_order_summary(order)

        print(f"Order placed successfully!")
        print(f"  Check logs/trading_bot_*.log for detailed information.")

        sys.exit(0)

    except ValueError as e:
        print(f"\nValidation Error: {e}")
        logger.error(f"Validation error: {e}")
        sys.exit(1)

    except Exception as e:
        print(f"\nError: {type(e).__name__}")
        print(f"  {e}")
        logger.error(f"Fatal error: {type(e).__name__}: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
