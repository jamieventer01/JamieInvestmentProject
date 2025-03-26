import pandas as pd
import numpy as np
import mysql.connector
import os
import pandas as pd
import mysql.connector

# Load file path from environment variable
Path = os.getenv("SHARE_PRICES_PATH", "/Users/jamieventer/sharetrading/share_prices.csv")


# This function retrieves raw stock data from my MySQL database
def get_raw_stock_data():
    db_config = {
        "host": "localhost",
        "user": "root",
        "password": "Jamie!venter123",
        "database": "investment_stocks",
    }

    conn = None
    try:
        # Establish connection
        conn = mysql.connector.connect(**db_config)
        query = "SELECT * FROM share_prices"
        df = pd.read_sql(query, conn)  # Fetch data into DataFrame
        return df  # Return data if successful

    except mysql.connector.Error as e:
        print("Error: Unable to connect to the database.")
        return pd.DataFrame()  # Return empty DataFrame to prevent crashes

    finally:
        if conn is not None and conn.is_connected():
            conn.close()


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

    buy_mean = df.loc[df[buysell_signal] == "buy", fwd_return].mean()
    sell_mean = df.loc[df[buysell_signal] == "sell", fwd_return].mean()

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

    # Merge buy and sell returns on the year column
    yearly_return = pd.merge(buy_mean, sell_mean, on="Date", how="outer").fillna(0)

    return yearly_return

# Everything from coding styles, One from technical skills
