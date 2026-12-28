# Historical example data

`stock_sample.csv` is a five-column subset (AAPL, AMZN, GOOG, MSFT, NFLX, plus date) of the example stock dataset supplied with Plotly Python via `plotly.express.data.stocks()` (105 weekly observations, January 1, 2018 through December 30, 2019). The values are normalized to 1.0 at the start of the dataset, **not dollar-denominated share prices or live quotations**. The app multiplies these values by 100 to display a convenient index level. Ratios and percentage changes remain unchanged.

Source and example usage: https://plotly.com/python/time-series/

Project: https://github.com/plotly/plotly.py

The included Plotly license applies to the source package; see PLOTLY_LICENSE.txt. This sample is for learning and demonstration, not a licensed live market feed. Users can upload their own authorized date/price CSV to run the same engine on other price series. No data is downloaded at runtime.
