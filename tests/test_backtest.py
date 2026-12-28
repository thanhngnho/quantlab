import numpy as np
import pandas as pd
import pytest
from backtest import run_backtest


def series(values):
    return pd.Series(values, index=pd.date_range("2020-01-01", periods=len(values)), dtype=float)


def test_signal_does_not_execute_same_close():
    result = run_backtest(series([10, 11, 12, 20, 22, 24]), 2, 3, 100, 0)
    assert result.history["signal"].iloc[2] == 1
    assert result.history["position"].iloc[2] == 0
    assert result.trades.iloc[0]["date"] == result.history.index[3]
    assert result.trades.iloc[0]["price"] == 20
    assert result.history["equity"].iloc[3] == 100
    assert result.history["equity"].iloc[-1] == pytest.approx(120)


def test_buy_and_hold_entry_fee():
    result = run_backtest(series([10, 11, 12, 13, 14]), 2, 3, 100, .01)
    assert result.history["buy_hold"].iloc[0] == pytest.approx(100 / 1.01)
    assert result.history["buy_hold"].iloc[-1] == pytest.approx(140 / 1.01)


def test_sell_and_fee_accounting():
    # Long at 13, then crosses below after a decline, sell at following close.
    result = run_backtest(series([10, 11, 12, 13, 3, 2, 1]), 2, 3, 100, .01)
    assert result.trades["side"].tolist() == ["BUY", "SELL"]
    buy, sell = result.trades.iloc[0], result.trades.iloc[1]
    assert buy["date"] < sell["date"]
    expected = (100 / (buy["price"] * 1.01)) * sell["price"] * .99
    assert result.history["equity"].iloc[-1] == pytest.approx(expected)
    assert result.trades["fee"].sum() > 0


def test_no_trade_in_flat_series():
    result = run_backtest(series([10] * 7), 2, 3, 100, 0)
    assert result.trades.empty
    assert result.strategy_return == 0
    assert result.max_drawdown == 0


def test_future_prices_cannot_change_earlier_results():
    first = series([10, 11, 12, 13, 14, 15, 16, 17])
    second = first.copy()
    second.iloc[5:] = [30, 1, 50]
    r1 = run_backtest(first, 2, 3, 100, 0)
    r2 = run_backtest(second, 2, 3, 100, 0)
    pd.testing.assert_frame_equal(r1.history.iloc[:5], r2.history.iloc[:5])


def test_drawdown():
    result = run_backtest(series([10, 11, 12, 13, 12, 11, 10]), 2, 3, 100, 0)
    assert -1 <= result.max_drawdown < 0


@pytest.mark.parametrize("values", [[10, 11, np.nan, 12, 13], [10, 11, 0, 12, 13]])
def test_invalid_prices(values):
    with pytest.raises(ValueError):
        run_backtest(series(values), 2, 3)


def test_invalid_windows():
    with pytest.raises(ValueError):
        run_backtest(series([1, 2, 3, 4, 5]), 3, 2)
