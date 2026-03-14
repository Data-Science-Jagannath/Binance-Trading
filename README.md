# Binance Futures Testnet — Trading Bot

A clean, production-structured Python CLI application that places orders on the **Binance Futures Testnet (USDT-M)**. Built with a clear separation between the API client layer, order logic, input validation, and CLI interface.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package marker
│   ├── client.py            # Binance REST API client (auth + requests)
│   ├── orders.py            # Order placement logic + response formatter
│   ├── validators.py        # CLI input validation
│   └── logging_config.py    # Structured file + console logging setup
├── logs/
│   ├── market_order_sample.log
│   └── limit_order_sample.log
├── cli.py                   # CLI entry point (argparse)
├── .env.example             # Template for credentials
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet Credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with your GitHub account
3. Go to **API Key** section and generate a key pair
4. Copy the **API Key** and **Secret Key**

### 2. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/trading-bot.git
cd trading-bot

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
```

Edit `.env` and fill in your keys:

```
BINANCE_API_KEY=your_testnet_api_key_here
BINANCE_API_SECRET=your_testnet_api_secret_here
```

> ⚠️ Never commit your `.env` file. It is already in `.gitignore`.

---

## How to Run

### MARKET Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01
```

### MARKET Order (SELL)
```bash
python cli.py --symbol ETHUSDT --side SELL --type MARKET --qty 0.1
```

### LIMIT Order (SELL at target price)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --qty 0.01 --price 90000
```

### LIMIT Order (BUY below market)
```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --qty 0.01 --price 75000
```

### STOP_MARKET Order (bonus — triggers market order at stop price)
```bash
python cli.py --symbol BTCUSDT --side SELL --type STOP_MARKET --qty 0.01 --price 79000
```

### Help / All Options
```bash
python cli.py --help
```

---

## Example Output

```
╔══════════════════════════════════════════════════════╗
║      Binance Futures Testnet — Trading Bot           ║
╚══════════════════════════════════════════════════════╝

  ┌─────────────────────────────────────────────┐
  │            ORDER REQUEST SUMMARY             │
  ├─────────────────────────────────────────────┤
  │  Symbol     : BTCUSDT                        │
  │  Side       : BUY                            │
  │  Type       : MARKET                         │
  │  Quantity   : 0.01                           │
  │  Price      : N/A (MARKET)                   │
  └─────────────────────────────────────────────┘

  Submitting MARKET order …

====================================================
  ORDER RESPONSE
====================================================
  Order ID    : 4751839201
  Symbol      : BTCUSDT
  Side        : BUY
  Type        : MARKET
  Status      : FILLED
  Orig Qty    : 0.01
  Exec Qty    : 0.01
  Avg Price   : 83412.50
  Price       : 0
  Time        : 1720616522001
====================================================

  ✔  Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` (one file per day).

- **File log**: captures DEBUG level and above (full request/response details, with signatures redacted)
- **Console log**: captures INFO level and above (clean summary output)

Sample log files are included in the `logs/` directory.

---
.venv\Scripts\activate.bat


## CLI Arguments

| Argument   | Required | Description                                   |
|------------|----------|-----------------------------------------------|
| `--symbol` | ✅ Yes   | Trading pair, e.g. `BTCUSDT`                  |
| `--side`   | ✅ Yes   | `BUY` or `SELL`                               |
| `--type`   | ✅ Yes   | `MARKET`, `LIMIT`, or `STOP_MARKET`           |
| `--qty`    | ✅ Yes   | Quantity to trade (e.g. `0.01`)               |
| `--price`  | ⚠️ Conditional | Required for `LIMIT` and `STOP_MARKET` |

---

## Error Handling

The bot handles the following error scenarios gracefully:

| Error Type              | Behaviour                                        |
|-------------------------|--------------------------------------------------|
| Invalid CLI input        | Prints clear message, exits with code 1         |
| Missing credentials      | Explains what to set, exits with code 1         |
| Binance API error        | Shows error code + message from Binance         |
| Network / timeout        | Reports connection failure cleanly              |
| Unexpected exception     | Logs full traceback to file, clean msg to user  |

---

## Assumptions

- Uses **Binance Futures Testnet (USDT-M)** only — not mainnet
- Minimum order quantities follow Binance Testnet rules (e.g. 0.001 BTC for BTCUSDT)
- LIMIT orders default to `timeInForce=GTC` (Good Till Cancel)
- API credentials are stored in `.env` (not committed to source control)
- Python 3.10+ required (uses `tuple[str, str]` type hint syntax)

---

## Dependencies

```
requests>=2.31.0       # HTTP client for REST API calls
python-dotenv>=1.0.0   # Loads .env credentials
```

---

## License

MIT — free to use and modify.
