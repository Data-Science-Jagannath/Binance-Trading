import argparse
import os
import sys

from dotenv import load_dotenv

from bot.client import BinanceClient, BinanceAPIError
from bot.logging_config import setup_logger
from bot.orders import place_order, format_order_response
from bot.validators import validate_all, ValidationError

load_dotenv()
logger = setup_logger("cli")

def _print_banner():
    print("\n Binance Futures Testnet — Trading Bot")


def _print_order_summary(params: dict):
    print("\n ORDER REQUEST SUMMARY")
    print(f"Symbol: {params['symbol']:<30}│")
    print(f"Side: {params['side']:<30}│")
    print(f"Type: {params['order_type']:<30}│")
    print(f"Quantity: {params['quantity']:<30}│")
    price_display = str(params['price']) if params['price'] else "N/A (MARKET)"
    print(f"Price: {price_display:<30}│")
    print("\n")


def _get_credentials() -> tuple[str, str]:
    api_key = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret = os.getenv("BINANCE_API_SECRET", "").strip()
    if not api_key or not api_secret:
        print("\n API credentials not found.")
        print("\n Please set BINANCE_API_KEY and BINANCE_API_SECRET")
        print("\n in a .env file or as environment variables.")
        sys.exit(1)
    return api_key, api_secret


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Place orders on Binance Futures Testnet (USDT-M).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py --symbol BTCUSDT --side BUY  --type MARKET     --qty 0.01
  python cli.py --symbol BTCUSDT --side SELL --type LIMIT       --qty 0.01 --price 80000
  python cli.py --symbol ETHUSDT --side BUY  --type STOP_MARKET --qty 0.1  --price 2000
        """,
    )
    parser.add_argument(
        "--symbol", required=True,
        help="Trading pair symbol, e.g. BTCUSDT",
    )
    parser.add_argument(
        "--side", required=True,
        help="Order side: BUY or SELL",
    )
    parser.add_argument(
        "--type", dest="order_type", required=True,
        help="Order type: MARKET | LIMIT | STOP_MARKET",
    )
    parser.add_argument(
        "--qty", required=True,
        help="Order quantity (e.g. 0.01 for BTC)",
    )
    parser.add_argument(
        "--price", default=None,
        help="Order price — required for LIMIT/STOP_MARKET orders",
    )
    return parser


# ------------------------------------------------------------------
# Main
# ------------------------------------------------------------------

def main():
    _print_banner()

    parser = build_parser()
    args = parser.parse_args()

    # ── 1. Validate inputs ──────────────────────────────────────────
    logger.info("Validating user input …")
    try:
        params = validate_all(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.qty,
            price=args.price,
        )
    except ValidationError as exc:
        print(f"✖  Validation error: {exc}")
        logger.error(f"Validation error: {exc}")
        sys.exit(1)

    _print_order_summary(params)

    # ── 2. Load credentials & init client ──────────────────────────
    api_key, api_secret = _get_credentials()
    logger.info("Initialising Binance client …")

    try:
        client = BinanceClient(api_key=api_key, api_secret=api_secret)
    except ValueError as exc:
        print(f"Client init error: {exc}")
        logger.error(f"Client init error: {exc}")
        sys.exit(1)

    # ── 3. Place order ──────────────────────────────────────────────
    print(f"  Submitting {params['order_type']} order …")
    logger.info(
        f"Submitting order — {params['order_type']} {params['side']} "
        f"{params['quantity']} {params['symbol']}"
    )

    try:
        response = place_order(
            client=client,
            symbol=params["symbol"],
            side=params["side"],
            order_type=params["order_type"],
            quantity=params["quantity"],
            price=params["price"],
        )
    except BinanceAPIError as exc:
        print(f"\n✖  Binance API Error [{exc.code}]: {exc.message}")
        logger.error(f"Order failed — Binance API Error [{exc.code}]: {exc.message}")
        sys.exit(1)
    except ConnectionError:
        print("\nNetwork error: could not reach Binance Testnet.")
        print("Check your internet connection and try again.")
        logger.error("Network error — could not reach Binance Testnet.")
        sys.exit(1)
    except Exception as exc:
        print(f"\n Unexpected error: {exc}")
        logger.exception(f"Unexpected error during order placement: {exc}")
        sys.exit(1)

    # ── 4. Print result ─────────────────────────────────────────────
    print(format_order_response(response))
    print(f"\n Order placed successfully!\n")
    logger.info(
        f"Order completed — orderId={response.get('orderId')}  "
        f"status={response.get('status')}  execQty={response.get('executedQty')}"
    )


if __name__ == "__main__":
    main()
