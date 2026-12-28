"""Small ending-at-close, long-only moving-average backtesting engine."""
from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass
class BacktestResult:
    history: pd.DataFrame
    trades: pd.DataFrame
    initial_cash: float
    fee_rate: float

    @property
    def strategy_return(self) -> float:
        return self.history["equity"].iloc[-1] / self.initial_cash - 1

    @property
    def benchmark_return(self) -> float:
        return self.history["buy_hold"].iloc[-1] / self.initial_cash - 1

    @property
    def max_drawdown(self) -> float:
        # Include opening capital in the running peak, even if the first trade costs a fee.
        equity = pd.concat([pd.Series([self.initial_cash]), self.history["equity"]], ignore_index=True)
        return float((equity / equity.cummax() - 1).min())


def run_backtest(
    prices: pd.Series,
    short_window: int = 4,
    long_window: int = 12,
    initial_cash: float = 10_000,
    fee_rate: float = 0.001,
) -> BacktestResult:
    """Signal at observation t; execute at observation t+1's closing price.

    A portfolio can be all cash or invested in a fractional long position.
    Fees are proportional to traded value on both buys and sells. No leverage.
    Positions are marked to closing values at the end (no forced liquidation).
    """
    if not isinstance(prices.index, pd.DatetimeIndex):
        raise ValueError("Prices must have a date index.")
    if not prices.index.is_monotonic_increasing or not prices.index.is_unique:
        raise ValueError("Price dates must be unique and sorted.")
    if not (2 <= short_window < long_window < len(prices)):
        raise ValueError("Use 2 <= short window < long window < number of observations.")
    if not np.isfinite(initial_cash) or initial_cash <= 0:
        raise ValueError("Initial capital must be positive.")
    if not np.isfinite(fee_rate) or not 0 <= fee_rate < 1:
        raise ValueError("Fee must be between 0 and 100%.")
    prices = prices.astype(float)
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any():
        raise ValueError("All prices must be finite and positive.")

    history = pd.DataFrame({"price": prices})
    history["short_ma"] = prices.rolling(short_window).mean()
    history["long_ma"] = prices.rolling(long_window).mean()
    history["signal"] = (
        history["long_ma"].notna() & (history["short_ma"] > history["long_ma"])
    ).astype(int)
    # Crucial: a decision made with close t cannot execute at that same close.
    history["target"] = history["signal"].shift(1, fill_value=0)

    cash = float(initial_cash)
    units = 0.0
    trades: list[dict] = []
    values, positions = [], []
    for date, row in history.iterrows():
        price, target = float(row["price"]), int(row["target"])
        if target == 1 and units == 0:
            # Buying with all cash must leave enough to pay the fee.
            units = cash / (price * (1 + fee_rate))
            fee = units * price * fee_rate
            trades.append({"date": date, "side": "BUY", "price": price,
                           "units": units, "fee": fee})
            cash = 0.0
        elif target == 0 and units > 0:
            proceeds = units * price
            fee = proceeds * fee_rate
            cash = proceeds - fee
            trades.append({"date": date, "side": "SELL", "price": price,
                           "units": units, "fee": fee})
            units = 0.0
        values.append(cash + units * price)
        positions.append(int(units > 0))

    history["equity"] = values
    history["position"] = positions
    # Benchmark buys at the first close with the same entry fee, then holds.
    benchmark_units = initial_cash / (float(prices.iloc[0]) * (1 + fee_rate))
    history["buy_hold"] = prices * benchmark_units
    return BacktestResult(
        history=history,
        trades=pd.DataFrame(trades, columns=["date", "side", "price", "units", "fee"]),
        initial_cash=float(initial_cash),
        fee_rate=float(fee_rate),
    )
