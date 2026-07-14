"""
Lightweight tests using a mocked Binance client, so the core logic
(validation + order orchestration) can be verified without hitting
the network or needing real testnet credentials.
"""

import sys
import os
from unittest.mock import MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from bot.orders import place_order
from bot.validators import ValidationError, validate_order_params


def test_validate_order_params_market():
    cleaned = validate_order_params("btcusdt", "buy", "market", "0.01")
    assert cleaned == {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 0.01,
        "price": None,
    }


def test_validate_order_params_limit_requires_price():
    try:
        validate_order_params("BTCUSDT", "SELL", "LIMIT", "0.01")
        assert False, "expected ValidationError"
    except ValidationError:
        pass


def test_place_order_market_success():
    mock_client = MagicMock()
    mock_client.place_order.return_value = {
        "orderId": 111,
        "status": "FILLED",
        "executedQty": "0.01",
        "avgPrice": "60000.00",
    }
    result = place_order(mock_client, "BTCUSDT", "BUY", "MARKET", 0.01)
    assert result["success"] is True
    assert "Order ID:     111" in result["response_summary"]


def test_place_order_limit_success():
    mock_client = MagicMock()
    mock_client.place_order.return_value = {
        "orderId": 222,
        "status": "NEW",
        "executedQty": "0.00",
        "avgPrice": "0.00",
    }
    result = place_order(mock_client, "BTCUSDT", "SELL", "LIMIT", 0.01, 65000)
    assert result["success"] is True
    assert "Price:    65000" in result["request_summary"]


def test_place_order_invalid_input_never_calls_api():
    mock_client = MagicMock()
    result = place_order(mock_client, "BTC", "BUY", "MARKET", 0.01)  # bad symbol
    assert result["success"] is False
    mock_client.place_order.assert_not_called()


if __name__ == "__main__":
    test_validate_order_params_market()
    test_validate_order_params_limit_requires_price()
    test_place_order_market_success()
    test_place_order_limit_success()
    test_place_order_invalid_input_never_calls_api()
    print("All tests passed.")
