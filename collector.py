"""Downloads intraday share prices from Alpha Vantage and saves them in MySQL.

Example: python collector.py AAPL IBM --interval 5
"""

import argparse
import os
import sys

import mysql.connector
import requests
from dotenv import load_dotenv

API_URL = "https://www.alphavantage.co/query"
INTERVALS = (1, 5, 15, 30, 60)

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS prices (
    symbol VARCHAR(20) NOT NULL,
    interval_minutes TINYINT NOT NULL,
    traded_at DATETIME NOT NULL,
    open_price DECIMAL(12, 4) NOT NULL,
    high_price DECIMAL(12, 4) NOT NULL,
    low_price DECIMAL(12, 4) NOT NULL,
    close_price DECIMAL(12, 4) NOT NULL,
    volume BIGINT NOT NULL,
    PRIMARY KEY (symbol, interval_minutes, traded_at)
)
"""

# Running the collector again updates old rows instead of adding copies.
SAVE_PRICE = """
INSERT INTO prices
    (symbol, interval_minutes, traded_at, open_price, high_price, low_price, close_price, volume)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
ON DUPLICATE KEY UPDATE
    open_price = VALUES(open_price),
    high_price = VALUES(high_price),
    low_price = VALUES(low_price),
    close_price = VALUES(close_price),
    volume = VALUES(volume)
"""


class CollectorError(Exception):
    """A problem the user can act on."""


def parse_prices(payload, symbol, interval):
    """Turns one Alpha Vantage answer into database rows."""
    series = payload.get(f"Time Series ({interval}min)")
    if series is None:
        # Alpha Vantage reports limits and bad symbols with status 200 and one of these keys.
        reason = next((payload[key] for key in ("Error Message", "Note", "Information") if key in payload), "no prices returned")
        raise CollectorError(f"{symbol}: {reason}")
    return [
        (symbol, interval, time, bar["1. open"], bar["2. high"], bar["3. low"], bar["4. close"], bar["5. volume"])
        for time, bar in series.items()
    ]


def fetch_prices(symbol, interval, api_key):
    params = {"function": "TIME_SERIES_INTRADAY", "symbol": symbol, "interval": f"{interval}min", "apikey": api_key}
    try:
        response = requests.get(API_URL, params=params, timeout=30)
        response.raise_for_status()
        return parse_prices(response.json(), symbol, interval)
    except requests.RequestException as error:
        # The full error holds the request address, which includes the key.
        raise CollectorError(f"{symbol}: could not reach Alpha Vantage ({type(error).__name__})") from None


def save_prices(connection, rows):
    with connection.cursor() as cursor:
        cursor.execute(CREATE_TABLE)
        cursor.executemany(SAVE_PRICE, rows)
    connection.commit()


def read_setting(name):
    value = os.getenv(name)
    if not value:
        raise CollectorError(f"{name} is missing. Copy .env.example to .env and fill it in.")
    return value


def collect(symbols, interval):
    api_key = read_setting("ALPHA_VANTAGE_API_KEY")
    connection = mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=read_setting("DB_USER"),
        password=os.getenv("DB_PASSWORD", ""),
        database=read_setting("DB_NAME"),
    )
    try:
        for symbol in symbols:
            rows = fetch_prices(symbol.upper(), interval, api_key)
            save_prices(connection, rows)
            print(f"{symbol.upper()}: saved {len(rows)} prices")
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description="Save intraday share prices in MySQL.")
    parser.add_argument("symbols", nargs="+", help="share symbols, such as AAPL IBM")
    parser.add_argument("--interval", type=int, choices=INTERVALS, default=5, help="minutes between prices")
    args = parser.parse_args()
    load_dotenv()
    try:
        collect(args.symbols, args.interval)
    except (CollectorError, mysql.connector.Error) as error:
        sys.exit(f"Error: {error}")


if __name__ == "__main__":
    main()
