from unittest.mock import MagicMock

import pytest
import requests

import collector

BAR = {"1. open": "10.1", "2. high": "11", "3. low": "9.5", "4. close": "10.8", "5. volume": "1200"}


def test_prices_become_rows():
    payload = {"Time Series (5min)": {"2026-01-02 10:00:00": BAR}}
    assert collector.parse_prices(payload, "IBM", 5) == [
        ("IBM", 5, "2026-01-02 10:00:00", "10.1", "11", "9.5", "10.8", "1200")
    ]


@pytest.mark.parametrize("key", ["Error Message", "Note", "Information"])
def test_api_messages_are_shown(key):
    with pytest.raises(collector.CollectorError, match="daily limit"):
        collector.parse_prices({key: "daily limit"}, "IBM", 5)


def test_empty_answer_is_an_error():
    with pytest.raises(collector.CollectorError, match="no prices"):
        collector.parse_prices({}, "IBM", 5)


def test_network_error_does_not_show_the_key(monkeypatch):
    def fail(*_args, **_kwargs):
        raise requests.ConnectionError("https://host/?apikey=secret-key")

    monkeypatch.setattr(requests, "get", fail)
    with pytest.raises(collector.CollectorError) as caught:
        collector.fetch_prices("IBM", 5, "secret-key")
    assert "secret-key" not in str(caught.value)


def test_missing_setting_is_explained(monkeypatch):
    monkeypatch.delenv("ALPHA_VANTAGE_API_KEY", raising=False)
    with pytest.raises(collector.CollectorError, match="ALPHA_VANTAGE_API_KEY is missing"):
        collector.collect(["IBM"], 5)


def test_rows_are_saved_and_committed():
    connection = MagicMock()
    rows = [("IBM", 5, "2026-01-02 10:00:00", "10.1", "11", "9.5", "10.8", "1200")]
    collector.save_prices(connection, rows)
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.executemany.assert_called_once_with(collector.SAVE_PRICE, rows)
    connection.commit.assert_called_once()
