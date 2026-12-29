from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from backtest import run_backtest
from data_loader import sample_data


def test_stock_comparisons():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app.py")).run(timeout=20)
    stocks = sample_data()
    for name, ticker in zip(app.radio[0].options[:-1], stocks.columns, strict=True):
        app.radio[0].set_value(name).run(timeout=20)
        assert not app.exception
        result = run_backtest(stocks[ticker] * 100)
        table = next(
            m.value for m in app.markdown if "Results after simulated fees" in m.value
        )
        for col in ["equity", "buy_hold"]:
            assert f"{result.history[col].iloc[-1]:,.2f}" in table
        for value in (
            result.strategy_return,
            result.benchmark_return,
            result.max_drawdown,
        ):
            assert f"{value:.2%}" in table
    app.date_input[0].set_value((date(2018, 1, 1), date(2018, 1, 29))).run(timeout=20)
    assert not app.exception
    assert app.slider[0].value == 3
    assert any("fixed at 4 weeks" in m.value for m in app.markdown)
    assert any("5 prices" in c.value for c in app.caption)
    app.radio[0].set_value("Upload CSV").run(timeout=20)
    assert not app.exception
    assert len(app.get("file_uploader")) == 1
