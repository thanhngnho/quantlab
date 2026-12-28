# QuantLab – Algorithmic Trading Backtester

QuantLab is an interactive trading simulation tool I developed to explore the intersection of software engineering, financial markets, and quantitative analysis. The application allows users to experiment with moving-average trading strategies and evaluate their performance using historical market data.

## Features

- Backtest moving-average crossover strategies across five stocks.
- Customize investment amounts, moving-average periods, and transaction fees.
- Compare strategy performance against a buy-and-hold benchmark.
- Visualize portfolio returns, trading signals, and maximum drawdown.
- Upload custom historical data and export backtesting results.

## Implementation

The backtesting engine uses rolling moving averages to generate trading signals, with trades executed at the next available observation to prevent look-ahead bias. Transaction costs are incorporated into the simulation to provide a more realistic performance comparison.

The project separates data processing, backtesting logic, and visualization into independent modules. Automated tests cover trading calculations, transaction fees, data validation, and edge cases.

## Technologies

- Python
- pandas and NumPy
- Streamlit
- Plotly
- Pytest

## Website
https://quantlab-qcapngq8bng6mfgexxdzh3.streamlit.app/

## Getting Started

Clone the repository and run `bash start.sh` from the project directory (locally)

## Future Improvements

- Additional trading strategies
- Live market data integration
- More advanced risk metrics
- Multi-asset portfolio backtesting

This project uses historical sample data and is intended for educational and research purposes.ß
