"""QuantLab — compare one trading rule with buying and holding."""

import io

import plotly.graph_objects as go
import streamlit as st

from backtest import run_backtest
from data_loader import read_price_csv, sample_data

st.set_page_config(page_title="QuantLab · Thanh Ho", layout="wide")
st.markdown(
    """
<style>
.block-container {max-width: 900px; padding: 4rem 1.3rem 3rem;}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] {gap: .8rem;}
.ql-byline {display:flex; align-items:center; gap:.6rem; font: 600 1rem system-ui;}
.ql-byline small {margin-left:auto; font: .85rem system-ui;}
.ql-intro h1 {font: 500 clamp(2rem,5vw,3.15rem)/1.09 Georgia,serif;
 letter-spacing:-.045em; padding:.95rem 0 .55rem;}
.ql-intro p {margin:0; max-width:43rem; line-height:1.55;}
[data-testid="stMarkdownContainer"] h2.ql-result {font: 500 clamp(1.38rem,3vw,1.85rem)/1.22 Georgia,serif;
 padding:.45rem 0 .25rem; letter-spacing:-.022em;}
.ql-table {width:100%; border-collapse:collapse; font-variant-numeric:tabular-nums;
 table-layout:fixed; font-size:1rem;}
.ql-table td,.ql-table th {padding:.56rem .15rem; border:0; border-bottom:1px solid #8796aa66;
 text-align:right; font-weight:400; overflow-wrap:anywhere;}
.ql-table tr>*:first-child {text-align:left; width:29%;}
.ql-table thead th,.ql-table tbody tr:first-child td {font-weight:650;}
.ql-line {display:inline-block; width:1.65rem; border-top:3px solid #3368ce; vertical-align:middle; margin-right:.4rem;}
.ql-line.hold {border-top:3px dashed #c26a27;}
@media(max-width:560px){
 .block-container {padding:3.8rem .95rem 2rem;}
 .ql-table {font-size:.86rem;}
 .ql-line {display:block;margin:0 0 .4rem auto;}
 .ql-table td,.ql-table th {padding:.52rem .07rem;}
}

.ql-byline {border-bottom:1px solid #bac7d5;padding-bottom:.6rem;letter-spacing:-.025em}
.ql-byline small {letter-spacing:0}
.ql-intro {display:flex;align-items:center;gap:1rem;padding:.7rem 0 .35rem}
.ql-intro h1 {padding:.45rem 0 .6rem;}
.ql-intro p {max-width:31rem;line-height:1.45}
.ql-intro svg {width:28%;margin-left:auto;flex:none}
[data-testid="stRadio"] [role="radiogroup"] {gap:0;display:grid; width:100%;grid-template-columns:repeat(6,1fr);border-block:1px solid #ccd6df;}
[data-testid="stRadio"] label {margin:0; padding:.55rem .1rem;justify-content:center;cursor:pointer;border-bottom:3px solid transparent}
[data-testid="stRadio"] label p {font-size:.9rem;}
[data-testid="stRadio"] label:has(:checked) {background:#e1ebff;color:#143d92;border-color:#245bb7}
[data-testid="stRadio"] label:hover {background:#eaf1ff;color:#11294e}
[data-testid="stRadio"] label:focus-within {outline:2px solid #285cc1;outline-offset:-2px}
.ql-result .amount {background:linear-gradient(transparent 70%,#ffd67777 70%);white-space:nowrap}
.ql-result + p {font-size:.96rem;margin-bottom:.75rem;}
.ql-table thead {background:#839aba18}
.ql-table th,.ql-table td {padding:.5rem .65rem}
.ql-table tbody tr:first-child td {font-size:1.18em}
@media(max-width:680px){
[data-testid="stRadio"] [role="radiogroup"] {grid-template-columns:repeat(3,1fr)}
.ql-intro {display:block;position:relative;padding:.45rem 0}
.ql-intro svg {position:absolute;right:0;top:0;width:29%}
.ql-intro h1 {max-width:68%;font-size:clamp(1.85rem,7.6vw,2.6rem)}
.ql-intro p {font-size:.93rem}
.ql-table td,.ql-table th {padding:.5rem .16rem}
.ql-table tbody tr:first-child td {font-size:1em}
}
@media(prefers-color-scheme:dark){.ql-intro svg {color:#36517b}}
</style>
<div class="ql-byline">QuantLab <small>Thanh Ho &nbsp; / &nbsp; Columbia ’29</small></div>
<div class="ql-intro"><div><h1>Trade or hold?</h1>
<p>I tried timing the market with a simple rule. It worked on Apple, so I tried four more stocks. Pick one to see how it went.</p></div>
<svg aria-hidden="true" viewBox="0 0 230 114" fill="none" stroke="#244974" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">
<defs><pattern id="squares" width="13" height="13" patternUnits="userSpaceOnUse"><path d="M13 0H0V13" stroke="#bccfe2" stroke-width="1"/></pattern></defs>
<rect x="5" y="5" width="220" height="104" fill="url(#squares)" stroke="none"/>
<path d="M6 90L25 70L34 78L50 58L64 71L74 63L96 76L120 58L153 76L185 48L194 54L221 18M207 20L221 18L220 32" stroke="#3166c5" stroke-width="3"/>
<path d="M12 100L43 92L56 96L85 86L120 92L157 83L190 85L226 68" stroke="#c26a27" stroke-dasharray="6 6"/>
<path d="M88 77Q100 25 144 35Q177 39 176 70Q178 79 190 75Q202 69 202 78Q200 93 167 86L85 85Z" fill="#ffda91"/>
<path d="M144 36L140 47M153 39L149 51M161 43L157 53M166 86Q162 70 142 71Q128 71 124 84" stroke-width="3"/>
<path d="M67 63L68 39L84 51Q96 47 106 51L121 39L120 62Q129 88 96 87Q60 89 67 63Z" fill="#ffedc8"/>
<path d="M76 67Q80 72 85 67M102 67Q106 72 111 67M92 73L95 73L94 75ZM94 75Q90 80 88 77M94 75Q97 80 100 77M61 71L73 73M61 78L73 76M114 73L127 70M114 76L127 78"/>
<path d="M72 86Q73 77 84 83Q90 91 72 86M104 86Q109 77 117 83Q122 90 104 86" fill="#fff5db"/>
<path d="M86 35H94L86 42H95M100 16H114L101 29H115" stroke="#356bd4"/>
</svg></div>
""",
    unsafe_allow_html=True,
)

companies = {
    "AAPL": "Apple",
    "AMZN": "Amazon",
    "GOOG": "Google",
    "MSFT": "Microsoft",
    "NFLX": "Netflix",
}
choice = st.radio(
    "Choose a stock or upload your own prices",
    [*companies.values(), "Upload CSV"],
    horizontal=True,
    label_visibility="collapsed",
)
sample = choice != "Upload CSV"
if sample:
    ticker = next(symbol for symbol, name in companies.items() if name == choice)
    prices = sample_data()[ticker] * 100
    unit = "weeks"
else:
    file = st.file_uploader("Choose a CSV with Date and Close columns", type=["csv"])
    st.caption("5–50,000 rows, up to 5 MB. Adjusted Close or Price also works.")
    if file is None:
        st.stop()
    try:
        prices = read_price_csv(io.BytesIO(file.getvalue()))
    except ValueError as exc:
        st.error(str(exc))
        st.stop()
    unit = "rows"

first, last = prices.index.min().date(), prices.index.max().date()
with st.expander("Change dates, amount or trading rule"):
    dates = st.date_input(
        "Dates to test",
        (first, last),
        min_value=first,
        max_value=last,
        key=f"dates-{choice}-{first}-{last}",
    )
    if len(dates) != 2:
        st.info("Choose an end date to finish the range.")
        st.stop()
    prices = prices[(prices.index.date >= dates[0]) & (prices.index.date <= dates[1])]
    if len(prices) < 5:
        st.warning("Widen the date range to include at least five prices.")
        st.stop()
    left, right = st.columns(2)
    cash = left.number_input("Starting money ($)", 100, 1_000_000, 10_000, 500)
    fee = right.number_input(
        "Fee for each buy or sell (%)", 0.0, 2.0, 0.10, 0.05, format="%.2f"
    )
    short_max = min(20, len(prices) - 2)
    short = left.slider(f"Short average ({unit})", 2, short_max, min(4, short_max))
    limit = min(40, len(prices) - 1)
    if short + 1 == limit:
        long = limit
        right.write(f"Long average fixed at {limit} {unit} for this range.")
    else:
        long = right.slider(
            f"Long average ({unit})", short + 1, limit, min(max(12, short + 1), limit)
        )
    st.caption(
        "Results update automatically. Each row counts as one price, even if the dates are uneven."
    )

result = run_backtest(prices, short, long, cash, fee / 100)
h, trades = result.history, result.trades
end_rule, end_hold = h["equity"].iloc[-1], h["buy_hold"].iloc[-1]
hold_peak = h["buy_hold"].cummax().clip(lower=cash)
hold_drop = (h["buy_hold"] / hold_peak - 1).min()
gap = round(float(end_rule), 2) - round(float(end_hold), 2)
winner = "The rule" if gap > 0 else "Buy and hold"
headline = (
    f"{winner} finished <span class='amount'>&#36;{abs(gap):,.2f}</span> ahead."
    if gap
    else "Both finished with the same amount."
)
label = f"{ticker} · historical weekly sample" if sample else "Your CSV"
st.caption(
    f"{label}  /  {h.index[0]:%b %d, %Y} – {h.index[-1]:%b %d, %Y}  /  {len(h):,} prices"
)
st.markdown(
    f"""
<h2 class="ql-result">{headline}</h2>
<p>Both started with &#36;{cash:,}. My rule invests when the average price over {short} {unit} is above the average over {long}. Otherwise it stays in cash.</p>
<table class="ql-table" aria-label="Results after simulated fees">
<thead><tr><th scope="col">Results</th><th scope="col"><span class="ql-line"></span>The rule</th>
<th scope="col"><span class="ql-line hold"></span>Buy &amp; hold</th></tr></thead>
<tbody>
<tr><th scope="row">End value</th><td>&#36;{end_rule:,.2f}</td><td>&#36;{end_hold:,.2f}</td></tr>
<tr><th scope="row">Return</th><td>{result.strategy_return:+.2%}</td><td>{result.benchmark_return:+.2%}</td></tr>
<tr><th scope="row">Worst drop</th><td>{result.max_drawdown:.2%}</td><td>{hold_drop:.2%}</td></tr>
</tbody></table>
""",
    unsafe_allow_html=True,
)
st.caption(
    "Worst drop is the biggest fall from a previous high, even if the portfolio recovered."
)
if trades.empty:
    st.info(
        "The rule stayed in cash for this whole period. Try a longer date range or a shorter average."
    )

BLUE, ORANGE = "#3368ce", "#c26a27"


def chart(fig, title, legend=False):
    fig.update_layout(
        height=285 if not legend else 405,
        hovermode="x unified",
        showlegend=True,
        legend=dict(
            orientation="h",
            y=-0.18 if legend else 1.02,
            yanchor="top" if legend else "bottom",
            x=0,
        ),
        margin=dict(l=6, r=14, t=10, b=6),
        xaxis=dict(showgrid=False, nticks=5, automargin=True),
        yaxis=dict(automargin=True, zeroline=False),
    )
    st.plotly_chart(
        fig, config={"displayModeBar": False, "scrollZoom": False}, key=title
    )


fig = go.Figure()
for col, name, color, dash in [
    ("buy_hold", "Buy & hold", ORANGE, "dash"),
    ("equity", "The rule", BLUE, "solid"),
]:
    fig.add_scatter(
        x=h.index,
        y=h[col],
        name=name,
        mode="lines",
        line=dict(color=color, width=2.5, dash=dash),
        hovertemplate=name + "   $%{y:,.2f}<extra></extra>",
    )
fig.update_yaxes(tickprefix="$", tickformat="~s", gridcolor="#8596ac33")
chart(fig, "Portfolio value")
st.caption(
    "Flat sections of the blue line usually mean the rule was sitting in cash. Hover or tap the chart to compare dates."
)

with st.expander("When did the rule buy and sell?"):
    st.write(f"{len(trades)} trades · ${trades['fee'].sum():,.2f} in simulated fees")
    st.caption(
        "Sample prices start at 100 and show relative changes."
        if sample
        else "Prices come from your file."
    )
    signals = go.Figure()
    for col, name, color, dash in [
        ("price", "Price", "#85888e", "solid"),
        ("short_ma", f"{short} {unit}", BLUE, "dot"),
        ("long_ma", f"{long} {unit}", ORANGE, "dash"),
    ]:
        signals.add_scatter(
            x=h.index,
            y=h[col],
            name=name,
            mode="lines",
            line=dict(color=color, dash=dash, width=2),
        )
    for side, symbol, color in [
        ("BUY", "triangle-up", BLUE),
        ("SELL", "triangle-down", ORANGE),
    ]:
        events = trades[trades["side"] == side]
        signals.add_scatter(
            x=events.date,
            y=events.price,
            name=side.title(),
            mode="markers",
            marker=dict(symbol=symbol, color=color, size=12),
        )
    chart(signals, "Signals", True)
    if not trades.empty:
        table = trades.round({"price": 3, "units": 4, "fee": 2})
        table["date"] = table.date.dt.date
        table.columns = [
            "Date",
            "Action",
            "Price index" if sample else "Price",
            "Units",
            "Fee ($)",
        ]
        st.dataframe(table, hide_index=True)
with st.expander("How I calculated this"):
    st.write(
        f"Buy and hold buys at the first close. The rule trades at the next closing price. It waits for {long} prices before comparing averages. Each average includes the latest close. If the averages tie, the rule chooses cash."
    )
    st.write(
        f"Both approaches pay {fee:.2f}% on each purchase or sale. They can buy fractional units and keep any shares at the end, valued at the last close. Cash earns no interest."
    )
    st.write(
        "The test leaves out taxes, spreads, market impact and dividends missing from the data. The CSV includes a row for every date. A position of 1 means invested and 0 means cash."
    )
    if sample:
        st.caption(
            "Source: Plotly’s stocks dataset, 2018–2019. Historical indexed values, not live quotes."
        )
st.download_button(
    "Download results (.csv)",
    h.to_csv(index_label="date").encode(),
    "quantlab_results.csv",
    "text/csv",
)
st.caption(
    "I used historical data and simulated money. This is a learning project, not a forecast."
)
