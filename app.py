"""QuantLab — interactive, educational strategy backtester."""
import io
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from backtest import run_backtest
from data_loader import read_price_csv, sample_data

st.set_page_config(page_title="QuantLab | Strategy backtester", page_icon="📈", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 3rem; max-width: 1400px;}
[data-testid="stSidebar"] {border-right:1px solid #293546;}
[data-testid="stMetric"] {background:#192230; border:1px solid #2a3749; border-radius:12px; padding:14px 16px;}
[data-testid="stMetricLabel"] {color:#a6b4c7;}
[data-testid="stMetricValue"] {font-size:1.8rem;}
h1,h2,h3 {letter-spacing:-0.02em;}
.ql-title {font-size:2.85rem;font-weight:760;letter-spacing:-.09rem;color:#e8edf6;line-height:1.15;margin:0;}
.ql-title span {color:#71d8c7;}
.ql-subtitle {color:#a9b6c8;margin:.35rem 0 1.3rem;max-width:760px;line-height:1.5}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="ql-title">Quant<span>Lab</span></div><p class="ql-subtitle">A simple sandbox for testing a moving-average strategy against a buy-and-hold benchmark.</p>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Backtest setup")
    source = st.radio("Data source", ["Historical sample", "Upload CSV"], horizontal=False)
    if source == "Historical sample":
        catalog = sample_data()
        ticker = st.selectbox("Stock", list(catalog.columns))
        # The sample is indexed, not a share quote. Scaling is just for presentation.
        prices = catalog[ticker] * 100
        price_title = "Indexed price (base = 100)"
        st.caption("Bundled weekly example · 2018–2019")
    else:
        file = st.file_uploader("Upload date + close CSV", type=["csv"])
        st.caption("Date and Close, Adjusted Close, or Price columns; maximum 50,000 rows.")
        if file is None:
            st.info("Upload a CSV to start. Or switch to Historical sample.")
            st.stop()
        try:
            prices = read_price_csv(io.BytesIO(file.getvalue()))
        except ValueError as exc:
            st.error(str(exc))
            st.stop()
        ticker = file.name.rsplit(".", 1)[0]
        price_title = "Closing price / value"

    first_date, last_date = prices.index.min().date(), prices.index.max().date()
    chosen = st.date_input(
        "Date range", value=(first_date, last_date), min_value=first_date,
        max_value=last_date, key=f"dates_{source}_{first_date}_{last_date}"
    )
    if not isinstance(chosen, (list, tuple)) or len(chosen) != 2:
        st.info("Select a start date and an end date.")
        st.stop()
    prices = prices[(prices.index.date >= chosen[0]) & (prices.index.date <= chosen[1])]
    if len(prices) < 5:
        st.warning("Choose a range containing at least five observations.")
        st.stop()

    st.divider()
    st.subheader("Strategy parameters")
    initial_cash = st.number_input("Starting virtual capital ($)", min_value=100, max_value=1_000_000, value=10_000, step=500)
    # Dynamic limits prevent invalid parameter combinations when the range changes.
    short = st.slider("Short moving average (observations)", 2, min(20, len(prices)-2), min(4, len(prices)-2))
    long_min, long_max = short + 1, min(max(40, short+1), len(prices)-1)
    if long_min == long_max:
        long = long_min
        st.caption(f"Long moving average: {long} observations (limited by selected range).")
    else:
        long = st.slider("Long moving average (observations)", long_min, long_max, min(max(12, long_min), long_max))
    fee_percent = st.number_input("Fee per transaction (%)", min_value=0.0, max_value=2.0, value=0.10, step=0.05, format="%.2f")
    st.caption("Changes are applied automatically. Windows count observations, not calendar days.")

result = run_backtest(prices, short, long, initial_cash, fee_percent / 100)
h = result.history
trades = result.trades

# Clearly show sample data provenance and stop confusion with real-time quotes.
st.caption(f"**{ticker}**  ·  {len(h)} observations  ·  {h.index[0]:%b %d, %Y} – {h.index[-1]:%b %d, %Y}"
           + ("  ·  Historical indexed sample, not live quotes" if source == "Historical sample" else "  ·  Uploaded CSV"))

m1, m2, m3, m4 = st.columns(4)
m1.metric("Final virtual value", f"${h['equity'].iloc[-1]:,.2f}")
m2.metric("Strategy return", f"{result.strategy_return:+.2%}")
m3.metric("Buy & hold return", f"{result.benchmark_return:+.2%}")
m4.metric("Max drawdown", f"{result.max_drawdown:.2%}")

CYAN = "#71d8c7"
BLUE = "#91a9ff"
PINK = "#f2a1a6"
MUTED = "#a5b3c7"
GRID = "#273344"

def style_chart(fig, y_title, height=360):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="#10151f", plot_bgcolor="#10151f",
        font={"color": "#a9b6c8", "size": 12}, height=height,
        margin={"l": 12, "r": 16, "t": 15, "b": 18}, hovermode="x unified",
        legend={"orientation": "h", "y": 1.11, "x": 0, "font": {"size": 11}},
        xaxis={"showgrid": False, "zeroline": False},
        yaxis={"title": y_title, "gridcolor": GRID, "zeroline": False},
    )
    return fig

st.subheader("Portfolio performance")
fig = go.Figure()
fig.add_trace(go.Scatter(x=h.index, y=h["equity"], name="Moving-average strategy", mode="lines",
                         line={"color": CYAN, "width": 2.8}, hovertemplate="$%{y:,.2f}<extra>Strategy</extra>"))
fig.add_trace(go.Scatter(x=h.index, y=h["buy_hold"], name="Buy & hold", mode="lines",
                         line={"color": BLUE, "width": 2, "dash": "dot"}, hovertemplate="$%{y:,.2f}<extra>Buy & hold</extra>"))
fig.add_hline(y=initial_cash, line_color="#586579", line_dash="dash", line_width=1)
st.plotly_chart(style_chart(fig, "Virtual portfolio ($)"), use_container_width=True, config={"displaylogo": False})

st.subheader("Price, moving averages & trades")
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=h.index, y=h["price"], name="Price", line={"color": "#d1dbe9", "width": 1.7}))
fig2.add_trace(go.Scatter(x=h.index, y=h["short_ma"], name=f"Short MA ({short})", line={"color": CYAN, "width": 2}))
fig2.add_trace(go.Scatter(x=h.index, y=h["long_ma"], name=f"Long MA ({long})", line={"color": "#f0bc73", "width": 2}))
for side, symbol, color in [("BUY", "triangle-up", CYAN), ("SELL", "triangle-down", PINK)]:
    events = trades[trades["side"] == side]
    fig2.add_trace(go.Scatter(x=events["date"], y=events["price"], name=side.title(), mode="markers",
                              marker={"symbol": symbol, "color": color, "size": 11, "line": {"width": 1, "color": "#10151f"}}))
st.plotly_chart(style_chart(fig2, price_title), use_container_width=True, config={"displaylogo": False})

st.subheader("Trade history")
st.caption(f"{len(trades)} executions  ·  Total simulated fees: ${trades['fee'].sum():,.2f}")
if trades.empty:
    st.info("No trades occurred during this date range with these parameters.")
else:
    table = trades.copy()
    table["date"] = table["date"].dt.strftime("%Y-%m-%d")
    table["price"] = table["price"].round(3)
    table["units"] = table["units"].round(4)
    table["fee"] = table["fee"].round(2)
    st.dataframe(table.rename(columns={"date":"Date", "side":"Side", "price":"Execution value",
                                       "units":"Units", "fee":"Fee ($)"}), hide_index=True, use_container_width=True)
st.download_button("Download backtest results (CSV)", h.to_csv(index_label="date").encode(), "quantlab_results.csv", "text/csv")

with st.expander("How this backtest works"):
    st.markdown(f"""
- The short average uses the previous {short} observations including the current close; the long average uses {long}.
- A positive signal means the short average is above the long average. A negative or unavailable signal means hold cash.
- A signal at one close is executed at the **next available close**, never the same close; this avoids using future price information.
- The strategy starts in cash and waits for enough observations to calculate both moving averages. The benchmark buys at the first close.
- The simulation supports fractional units and long positions only. Both strategies pay the entry fee, and the strategy also pays fees each time it exits or re-enters.
- Final positions are marked to the last price, without forced liquidation. Max drawdown is the largest percentage decline from a prior equity peak, including the starting capital.
    """)
    if source == "Historical sample":
        st.caption("Source: Plotly's built-in stocks example, 105 weekly observations from 2018–2019. Values are normalized, not actual share transaction prices. See the data README in the source repository.")
    st.caption("Learning simulation only. No predictions or trade recommendations. Ignores spread, market impact, taxes, dividends not reflected in input, and other real-world costs.")
