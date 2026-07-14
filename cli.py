#!/usr/bin/env python3
"""
CLI entry point for the Simplified Trading Bot (Binance Futures Testnet).

Usage examples:
    python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
    python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000

API credentials are read from the BINANCE_API_KEY / BINANCE_API_SECRET
environment variables (or a .env file), or can be passed explicitly
with --api-key / --api-secret.
"""

import argparse
import os
import sys

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesTestnetClient, BotAPIError
from bot.orders import place_order

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv is optional; env vars can be set directly instead

logger = setup_logging()


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Place MARKET or LIMIT orders on Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"], help="Order side")
    parser.add_argument(
        "--type", required=True, dest="order_type",
        choices=["MARKET", "LIMIT", "market", "limit"], help="Order type"
    )
    parser.add_argument("--quantity", required=True, type=float, help="Order quantity")
    parser.add_argument("--price", required=False, type=float, default=None, help="Limit price (required for LIMIT orders)")
    parser.add_argument("--api-key", required=False, default=os.getenv("BINANCE_API_KEY"), help="Binance Testnet API key (or set BINANCE_API_KEY)")
    parser.add_argument("--api-secret", required=False, default=os.getenv("BINANCE_API_SECRET"), help="Binance Testnet API secret (or set BINANCE_API_SECRET)")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    try:
        client = BinanceFuturesTestnetClient(args.api_key, args.api_secret)
    except BotAPIError as exc:
        logger.error("Startup failed: %s", exc)
        print(f"[FAILED] {exc}")
        return 1

    result = place_order(
        client,
        symbol=args.symbol,
        side=args.side,
        order_type=args.order_type,
        quantity=args.quantity,
        price=args.price,
    )

    if result["request_summary"]:
        print(result["request_summary"])
        print()

    if result["success"]:
        print(result["response_summary"])
        print()
        print("[SUCCESS] Order placed successfully.")
        return 0
    else:
        print(f"[FAILED] {result['error']}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
