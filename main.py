import os
import pandas as pd
import yfinance as yf

# CSV output path (same folder as this script)
Path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sp500_price_data.csv")

multiStocks = pd.DataFrame()
ticker_symbols = ['AAPL', 'META']

for ticker in ticker_symbols:
    # Get stock's data
    one_stock = yf.Ticker(ticker)
    historical_data = one_stock.history(period="max")

    # Write one stock to DataFrame
    df_historical = pd.DataFrame(historical_data)
    df_historical['Ticker'] = ticker

    # Join one stock with previous data
    multiStocks = pd.concat([multiStocks, df_historical])

multiStocks.to_csv(Path)
print(f"Saved data for {ticker_symbols} to {Path}")
