# import yfinance as yf
# import pandas as pd

# import yfinance as yf
# import pandas as pd
#
# # Get the list of S&P 500 companies
# url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'
# tables = pd.read_html(url)
# df_sp500 = tables[0]
#
# # Convert tickers containing '.' to '-'
# df_sp500['Symbol'] = df_sp500['Symbol'].str.replace('.', '-', regex=False)
#
# # Get the updated tickers
#
# sp500_tickers = df_sp500['Symbol'].tolist()
#
# # Initialize an empty DataFrame
# multiStocks = pd.DataFrame()
#
# # Loop through each ticker and fetch historical data
# for item in sp500_tickers:
#     print(f"Fetching data for {item}...")
#
#     try:
#         one_stock = yf.Ticker(item)
#         historical_data = one_stock.history(period="max")
#
#         if historical_data.empty:
#             print(f"Skipping {item}: No data found.")
#             continue
#
#         # Add the ticker column
#         historical_data['Ticker'] = item
#
#         # Append to main DataFrame
#         multiStocks = pd.concat([multiStocks, historical_data])
#
#     except Exception as e:
#         print(f"Error fetching {item}: {e}")
#
# # Save to CSV
# multiStocks.to_csv('//Users/jamieventer/sharetrading/share_prices.csv', index=True)
#
# print("Download complete!")

# import pandas as pd
import yfinance as yf
from Project_helpers import Path  # Import the parameterised file path


# multiStocks = pd.DataFrame()
# ticker_symbols = ['AAPL', 'META']

# for ticker in ticker_symbols:
#     # Get stock's data
#     one_stock = yf.Ticker(ticker)
#     historical_data = one_stock.history(period="max")
#
#     # Write one stock to DataFrame
#     df_historical = pd.DataFrame(historical_data)
#     df_historical['Ticker'] = ticker
#
#     # Join one stock with previous data
#     multiStocks = pd.concat([multiStocks, df_historical])

# multiStocks.to_csv(Path)


