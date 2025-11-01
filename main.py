import argparse
import yaml
from src.data_loader import load_data
from src.feature_engineering import prepare_features
from src.strategy.ema_crossover import EMACrossover
from src.backtest_engine import Backtest
from src.ml_model.train_model import train_model
from src.ml_model.predict import predict_signals

def run_backtest(df, symbol, config):
    """Runs the backtesting process."""
    print(f"\n--- Running Backtest for {symbol} ---")
    backtest_config = config['backtest']
    backtest = Backtest(
        df,
        EMACrossover,
        cash=backtest_config['initial_capital'],
        commission=backtest_config['commission'],
        slippage=backtest_config['slippage']
    )
    results = backtest.run()

    print("\n--- Backtest Results ---")
    for metric, value in results.items():
        print(f"{metric}: {value}")

    backtest.plot(filename=f"{symbol}_backtest_results.png")
    backtest.export_trade_log(filename=f"{symbol}_trade_log.csv")

def run_train(df, symbol, config):
    """Runs the model training process."""
    print(f"\n--- Training Model for {symbol} ---")
    ml_config = config['ml']
    train_model(df, symbol, model_type=ml_config['model_type'])

def run_predict(df, symbol):
    """Runs the prediction process."""
    print(f"\n--- Generating Predictions for {symbol} ---")
    predict_signals(df, symbol)

def main():
    """Main execution pipeline."""
    parser = argparse.ArgumentParser(description="Advanced Trading Analysis Platform")
    parser.add_argument('--symbol', type=str, required=True, help="Stock symbol to analyze (e.g., 'AAPL').")
    parser.add_argument('--mode', type=str, choices=['backtest', 'train', 'predict', 'full'], default='full',
                        help="Execution mode: 'backtest', 'train', 'predict', or 'full' (all steps).")

    args = parser.parse_args()

    with open('configs/settings.yaml', 'r') as f:
        config = yaml.safe_load(f)

    data_config = config['data']

    # --- 1. Data Loading ---
    print(f"--- Loading Data for {args.symbol} ---")
    df_raw = load_data(
        symbol=args.symbol,
        start_date=data_config['start_date'],
        end_date=data_config['end_date']
    )

    if df_raw is None or df_raw.empty:
        print(f"Could not load data for {args.symbol}. Exiting.")
        return

    # --- 2. Feature Engineering ---
    print("--- Preparing Features ---")
    df_featured = prepare_features(df_raw)

    # --- 3. Execute Mode ---
    if args.mode == 'full':
        run_train(df_featured, args.symbol, config)
        run_backtest(df_featured, args.symbol, config)
        run_predict(df_featured, args.symbol)
    elif args.mode == 'train':
        run_train(df_featured, args.symbol, config)
    elif args.mode == 'backtest':
        run_backtest(df_featured, args.symbol, config)
    elif args.mode == 'predict':
        run_predict(df_featured, args.symbol)

if __name__ == "__main__":
    main()
