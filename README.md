# Advanced Trading Analysis & Backtesting Platform

This project is a complete algorithmic trading platform for U.S. equities and ETFs. It provides an end-to-end workflow for data acquisition, feature engineering, backtesting, and AI-powered prediction. The modular structure allows for easy extension and customization of strategies and models.

## Features

- **Modular Architecture**: A clean, production-grade project structure that separates concerns, making the codebase easy to maintain and extend.
- **Flexible Data Ingestion**: Supports loading data from Yahoo Finance and local CSV files, with a flexible design to add more sources like Alpaca or Finnhub.
- **Dynamic Date Handling**: Automatically determines the correct end date for data fetching based on the U.S. market calendar (today or the previous trading day).
- **Comprehensive Feature Engineering**: Generates a wide range of technical indicators (EMAs, SMAs, RSI, MACD, Bollinger Bands, VWAP, ATR) and provides hooks for chart pattern recognition.
- **Robust Backtesting Engine**: A custom vectorized backtester that supports configurable transaction costs, slippage, and calculates key performance metrics (CAGR, Sharpe Ratio, Max Drawdown, etc.).
- **Machine Learning Module**: Train and predict with a `RandomForestClassifier`, including time-based data splitting and feature importance visualization.
- **Command-Line Interface**: An easy-to-use CLI for running different parts of the pipeline (e.g., training, backtesting, predicting).
- **Configuration Driven**: All major parameters are managed through a `settings.yaml` file, allowing for easy experimentation without code changes.

## Project Structure

```
Advanced-Trading-Analysis/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── src/
│   ├── data_loader.py
│   ├── feature_engineering.py
│   ├── backtest_engine.py
│   ├── strategy/
│   │   ├── base_strategy.py
│   │   ├── ema_crossover.py
│   │   └── pattern_recog.py
│   │
│   ├── ml_model/
│   │   ├── train_model.py
│   │   ├── predict.py
│   │   └── models/
│   │
│   └── utils.py
│
├── notebooks/
│   └── exploration.ipynb
│
├── configs/
│   └── settings.yaml
│
├── requirements.txt
├── README.md
└── main.py
```

## Setup and Installation

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/your-username/Advanced-Trading-Analysis.git
    cd Advanced-Trading-Analysis
    ```

2.  **Create a Virtual Environment**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Install Dependencies**
    ```bash
    pip install -r requirements.txt
    ```

## How to Use

The platform is controlled via the `main.py` script, which takes a stock symbol and an execution mode as command-line arguments.

### Configuration

Before running, you can customize the parameters in `configs/settings.yaml`. This file controls the data source, backtest settings, and machine learning model parameters.

### Execution Modes

There are four execution modes available:

1.  **Train (`--mode train`)**
    Trains the machine learning model on the historical data for the given symbol and saves the trained model to the `src/ml_model/models/` directory.

    ```bash
    python main.py --symbol AAPL --mode train
    ```

2.  **Backtest (`--mode backtest`)**
    Runs the `EMACrossover` strategy for the given symbol and outputs the performance metrics. It also saves a plot of the equity curve and a trade log.

    ```bash
    python main.py --symbol MSFT --mode backtest
    ```

3.  **Predict (`--mode predict`)**
    Loads the latest trained model for the given symbol and generates a prediction for the next trading day.

    ```bash
    python main.py --symbol NVDA --mode predict
    ```

4.  **Full (`--mode full`)**
    Runs the full pipeline in sequence: trains the model, runs the backtest, and generates a prediction. This is the default mode if none is specified.

    ```bash
    python main.py --symbol TQQQ --mode full
    # Or simply:
    python main.py --symbol TQQQ
    ```

### How the End Date Automatically Adjusts

The data loader is designed to be time-aware. When fetching data, if the `end_date` in `settings.yaml` is set to `"auto"`, the system will:
- Check if the U.S. stock market is currently open.
- If it is, it will use **today's date** as the end date to get the most up-to-date data.
- If the market is closed (either after hours or on a weekend/holiday), it will use the **previous trading day's date** as the end date.

This ensures that you are always working with the latest complete dataset, whether you're running analysis during market hours or not.
