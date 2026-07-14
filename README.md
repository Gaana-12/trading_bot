# Simplified Trading Bot — Binance Futures Testnet (USDT-M)

A small, structured Python CLI application for placing MARKET and LIMIT
orders on Binance Futures Testnet, built for the Python Developer
application task.

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance API wrapper (network layer)
│   ├── orders.py          # Order orchestration + summaries
│   ├── validators.py      # CLI input validation
│   └── logging_config.py  # Logging setup (console + rotating file)
├── tests/
│   └── test_bot.py        # Mocked unit tests (no network needed)
├── logs/
│   └── sample_market_and_limit_orders.log  # Example log output
├── cli.py                 # CLI entry point
├── requirements.txt
├── .env.example
└── README.md
```

## Setup

1. **Create a Binance Futures Testnet account** at
   https://testnet.binancefuture.com and generate an API key/secret
   from the testnet dashboard.

2. **Clone this repo and install dependencies:**
   ```bash
   git clone <your-repo-url>
   cd trading_bot
   python3 -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set your API credentials.** Copy `.env.example` to `.env` and fill
   in your testnet keys:
   ```bash
   cp .env.example .env
   ```
   ```
   BINANCE_API_KEY=your_testnet_api_key_here
   BINANCE_API_SECRET=your_testnet_api_secret_here
   ```
   Alternatively, export them as environment variables, or pass
   `--api-key` / `--api-secret` directly on the command line.

## How to Run

**Market order (BUY):**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

**Limit order (SELL):**
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 65000
```

Each run prints:
- the order request summary
- the order response (orderId, status, executedQty, avgPrice if available)
- a clear `[SUCCESS]` or `[FAILED]` message

All requests, responses, and errors are also written to
`logs/trading_bot.log` (rotating, 3 backups, 2 MB each).

## Running Tests

The test suite mocks the Binance client, so it runs without network
access or real credentials:

```bash
pip install pytest
pytest tests/
```
or simply:
```bash
python tests/test_bot.py
```

## Assumptions

- Only USDT-M Futures (not Coin-M) is targeted, per the assignment.
- Only `MARKET` and `LIMIT` order types are required; no bonus order
  type (Stop-Limit/OCO/TWAP/Grid) is implemented in this submission.
- `timeInForce=GTC` is used for LIMIT orders since the task didn't
  specify a value.
- Quantity/price precision (lot size, tick size) is assumed to be the
  caller's responsibility; the bot validates that values are positive
  numbers but does not enforce per-symbol exchange filters. Binance
  will reject orders that violate exchange filters, and that
  rejection is caught, logged, and surfaced as a `[FAILED]` message.
- `logs/sample_market_and_limit_orders.log` in this repo was generated
  with the API response mocked (no live testnet credentials are
  available in the build environment). Running `cli.py` with real
  testnet credentials will append genuine request/response logs to
  `logs/trading_bot.log` — do that before submitting to produce the
  required deliverable logs.

## Design Notes

- **Separation of concerns:** `client.py` is the only module that
  touches the network; `validators.py` rejects bad input before any
  API call is made; `orders.py` orchestrates the two and formats
  output; `cli.py` is a thin argument-parsing layer on top.
- **Error handling:** invalid CLI input, Binance API rejections
  (`BinanceAPIException`/`BinanceOrderException`), and network/timeout
  errors are all caught separately and turned into a clean
  `[FAILED] <reason>` message instead of a raw traceback.
- **Logging:** every outgoing request and incoming response/error is
  logged at DEBUG/INFO/ERROR to a rotating file, plus INFO+ to the
  console, so behavior is auditable without being noisy.
