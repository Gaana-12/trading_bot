"""
Thin wrapper around python-binance's Client, scoped to Binance Futures
Testnet (USDT-M). This is the only module that talks to the network,
which keeps the CLI and order logic easy to test/mock.
"""

import logging
from binance.client import Client
from binance.exceptions import BinanceAPIException, BinanceOrderException, BinanceRequestException

logger = logging.getLogger("trading_bot")

FUTURES_TESTNET_BASE_URL = "https://testnet.binancefuture.com"


class BotAPIError(Exception):
    """Raised when the exchange rejects a request or a network error occurs."""


class BinanceFuturesTestnetClient:
    """Wraps python-binance Client, pinned to the Futures Testnet endpoint."""

    def __init__(self, api_key: str, api_secret: str):
        if not api_key or not api_secret:
            raise BotAPIError("API key and secret must be provided (via env vars or CLI).")

        self._client = Client(api_key, api_secret, testnet=True)
        # python-binance's testnet=True already points futures calls at the
        # testnet base URL, but we set it explicitly for clarity/robustness
        # across library versions.
        self._client.FUTURES_URL = FUTURES_TESTNET_BASE_URL + "/fapi"
        logger.debug("Initialized Binance Futures Testnet client (base_url=%s)", FUTURES_TESTNET_BASE_URL)

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None) -> dict:
        """Place a MARKET or LIMIT order on USDT-M Futures Testnet.

        Logs the outgoing request and the raw response/error for the
        deliverable log files.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }
        if order_type == "LIMIT":
            params["price"] = price
            params["timeInForce"] = "GTC"

        logger.info("Submitting order request: %s", params)

        try:
            response = self._client.futures_create_order(**params)
            logger.info("Order response received: %s", response)
            return response
        except (BinanceAPIException, BinanceOrderException) as exc:
            logger.error("Binance API rejected the order: %s", exc)
            raise BotAPIError(f"Exchange rejected the order: {exc}") from exc
        except BinanceRequestException as exc:
            logger.error("Malformed request to Binance API: %s", exc)
            raise BotAPIError(f"Malformed request: {exc}") from exc
        except Exception as exc:  # network errors, timeouts, DNS issues, etc.
            logger.error("Network or unexpected error while placing order: %s", exc)
            raise BotAPIError(f"Network or unexpected error: {exc}") from exc
