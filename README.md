# Stock Market Data Collector

Downloads intraday share prices from [Alpha Vantage](https://www.alphavantage.co/) and saves them in MySQL. Running it again updates old rows instead of adding copies.

## Run it

You need Python 3.13, a MySQL server and a free Alpha Vantage key.

1. Install the packages: `pip install -r requirements.txt`
2. Create a database: `CREATE DATABASE stocks;`
3. Copy `.env.example` to `.env` and fill it in.
4. Collect prices:

```bash
python collector.py AAPL IBM --interval 5
```

The interval can be 1, 5, 15, 30 or 60 minutes. Free Alpha Vantage keys have a small daily limit, and some intraday data needs a paid plan. If that happens, the collector shows the message from Alpha Vantage.

## What is saved

All symbols go into one table, `prices`, with the symbol, interval, time, open, high, low and close price, and volume.

## Tests

```bash
pip install pytest
python -m pytest
```

## Licence

MIT, © 2026 Shabbir Ezzuddin Malegaonwala.
