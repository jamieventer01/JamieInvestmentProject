import os
import pandas as pd
import numpy as np
from urllib.parse import quote_plus
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# This function retrieves raw stock data from my MySQL database
def get_raw_stock_data():
    password = os.environ.get("MYSQL_PASSWORD", "")

    if not password:
        print("Error: MYSQL_PASSWORD environment variable is not set.")
        return pd.DataFrame()

    # quote_plus escapes special characters (e.g. '@') so they don't break the connection URL
    connection_url = f"mysql+mysqlconnector://root:{quote_plus(password)}@localhost/investment_stocks"

    engine = None
    try:
        engine = create_engine(connection_url)
        query = "SELECT * FROM share_prices"
        df = pd.read_sql(query, engine)  # Fetches data into DataFrame
        return df.drop_duplicates(subset=["Date", "Ticker"])  # Returns data if successful

    except SQLAlchemyError as e:
        print(f"Error: Unable to connect to the database. ({e})")
        return pd.DataFrame()  # Returns empty DataFrame to prevent crashes

    finally:
        if engine is not None:
            engine.dispose()


# This function calculates percentage change over specified periods and assigns buy/sell signals.
def get_change(df_change, numDays):

    for i in numDays:
        df_change["prev"] = df_change["Close"].shift(i)
        field_name = "prev_" + str(i) + "d"
        field_buysell = "buysell_" + str(i) + "d"
        df_change[field_name] = np.where(
            df_change["prev"] != 0,
            (df_change["Close"] / df_change["prev"] - 1) * 100,
            np.nan,
        )
        df_change[field_buysell] = np.where(df_change[field_name] >= 0, "buy", "sell")

    df_change["next"] = df_change["Close"].shift(-1)
    field_next = "next_" + str(1) + "d"
    df_change[field_next] = np.where(
        df_change["next"] != 0,
        (df_change["next"] / df_change["Close"] - 1) * 100,
        np.nan,
    )

    return df_change


# This function calculates the average forward return for buy and sell signals
def get_buysell_return(df, buysell_signal, fwd_return):

    buy_mean = df.loc[df[buysell_signal] == "buy", fwd_return].mean() * 100
    sell_mean = df.loc[df[buysell_signal] == "sell", fwd_return].mean() * 100

    return buy_mean, sell_mean


# This function calculates yearly average returns for buy and sell signals
def get_yearly_buysell_return(df, buysell_signal, fwd_return):

    # Filtering of buy and sell signals separately
    buy_df = df[df[buysell_signal] == "buy"]
    sell_df = df[df[buysell_signal] == "sell"]

    # Calculate mean returns by year for 'buy' and 'sell'
    buy_mean = buy_df.groupby("Date")[fwd_return].mean().reset_index(name="Buy Return")
    sell_mean = (
        sell_df.groupby("Date")[fwd_return].mean().reset_index(name="Sell Return")
    )

    yearly_return = pd.merge(buy_mean, sell_mean, on="Date", how="outer").fillna(0)

    return yearly_return
