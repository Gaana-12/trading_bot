"""
Order orchestration layer: validates input, calls the API client,
and formats a clean summary for the CLI to print.
"""

import logging

from .client import BinanceFuturesTestnetClient, BotAPIError
from .validators import validate_order_params, ValidationError

logger = logging.getLogger("trading_bot")


def build_request_summary(order: dict) -> str:
    lines = [
        "Order Request Summary",
        "----------------------",
        f"Symbol:   {order['symbol']}",
        f"Side:     {order['side']}",
        f"Type:     {order['order_type']}",
        f"Quantity: {order['quantity']}",
    ]
    if order["order_type"] == "LIMIT":
        lines.append(f"Price:    {order['price']}")
    return "\n".join(lines)


def build_response_summary(response: dict) -> str:
    lines = [
        "Order Response",
        "----------------------",
        f"Order ID:     {response.get('orderId')}",
        f"Status:       {response.get('status')}",
        f"Executed Qty: {response.get('executedQty')}",
    ]
    avg_price = response.get("avgPrice")
    if avg_price is not None:
        lines.append(f"Avg Price:    {avg_price}")
    return "\n".join(lines)


def place_order(client: BinanceFuturesTestnetClient, symbol, side, order_type, quantity, price=None) -> dict:
    """Validate input, submit the order, and return a result dict.

    Result dict shape:
        {"success": bool, "request_summary": str, "response_summary": str|None,
         "error": str|None, "raw_response": dict|None}
    """
    try:
        cleaned = validate_order_params(symbol, side, order_type, quantity, price)
    except ValidationError as exc:
        logger.error("Validation failed: %s", exc)
        return {
            "success": False,
            "request_summary": None,
            "response_summary": None,
            "error": str(exc),
            "raw_response": None,
        }

    request_summary = build_request_summary(cleaned)

    try:
        response = client.place_order(
            symbol=cleaned["symbol"],
            side=cleaned["side"],
            order_type=cleaned["order_type"],
            quantity=cleaned["quantity"],
            price=cleaned["price"],
        )
        return {
            "success": True,
            "request_summary": request_summary,
            "response_summary": build_response_summary(response),
            "error": None,
            "raw_response": response,
        }
    except BotAPIError as exc:
        return {
            "success": False,
            "request_summary": request_summary,
            "response_summary": None,
            "error": str(exc),
            "raw_response": None,
        }
