from dash import Input, Output
import pandas as pd
import plotly.graph_objects as go
from Project_layout import app
from Project_charts import (
    create_momentum_scatter,
    create_buysell_bar_chart,
    create_volume_chart,
    create_checklist_chart,
    create_residuals_normal_dist_chart,
    create_signal_bar
)
from Project_helpers import (
    get_raw_stock_data,
    get_change,
    get_buysell_return,
    get_yearly_buysell_return,
)
from Project_constants import num

df = get_raw_stock_data()


@app.callback(
    [
        Output("checklist_plot", "figure"),
        Output("checklist_plot_header", "children"),
        Output("volume_chart", "figure"),
        Output("volume_header", "children"),
        Output("signal_bar_header", "children"),
        Output("signal_bar_plot", "figure"),
        Output("residuals_norm_dist", "figure"),
        Output("residuals_norm_header", "children"),
        Output("momentum_signal_table", "columnDefs"),
        Output("momentum_signal_table", "rowData"),
        Output("signal_table_header", "children"),
        Output("mean_buysell_returns", "rowData"),
        Output("perf_table_header", "children"),
        Output("scatter_return_plot", "figure"),
        Output("scatter_header", "children"),
        Output("bar_buysell_return", "figure"),
        Output("buysell_header", "children"),
        Output("conclusion_text", "children"),
    ],
    [
        Input("ticker_select", "value"),
        Input("signal_select", "value"),
        Input("performance_select", "value"),
        Input("outlier_checkbox", "value"),
    ],
)
def sync_input(stock_selection, signal_name, performance_name, outlier_check):

    print(outlier_check)

    # Filter the stock data based on the selected ticker
    if len(df) == 0:
        fig_checklist = go.Figure()
        fig_checklist_header = "No data - Reload data from source"
        fig_volume = go.Figure()
        fig_volume_header = "No data - Reload data from source"
        fig_signal_bar_header = "No data - Reload data from source"
        fig_signal_bar = go.Figure()
        fig_residuals = go.Figure()
        fig_residual_header = "No data - Reload data from source"
        fig_buysell_signal_table_data = pd.DataFrame().to_dict("records")
        signal_table_header = "No data - Reload data from source"
        fig_buysell_perf_table_data = pd.DataFrame().to_dict("records")
        perf_table_header = "No data - Reload data from source"
        fig_scatter_mom = go.Figure()
        fig_scatter_header = "No data - Reload data from source"
        fig_bar_return = go.Figure()
        fig_bar_header = "No data - Reload data from source"
        investment_conclusion = "No data - Reload data from source"
    else:
        df_stock_data = df.loc[df["Ticker"] == stock_selection]
        df_stock_data = df_stock_data.sort_values(by=["Date"], ascending=True)

        df_stock_data['Date'] = df_stock_data['Date'].str.strip()
        df_stock_data['Date'] = pd.to_datetime(df_stock_data['Date'], errors='coerce', utc=True).dt.date

        # Calculate price changes
        df_price_changes = get_change(df_stock_data, num)
        fig_scatter_mom = create_momentum_scatter(df_price_changes, performance_name)

        # Try to access the checklist header, catch exception if list is empty
        try:
            fig_scatter_header = stock_selection + " momentum signal vs next day return"
            fig_checklist = create_checklist_chart(df_price_changes)
            fig_checklist_header = stock_selection + " multi line chart"
        except IndexError:
            fig_scatter_header = "No checklist options selected"
            fig_checklist = go.Figure()
            fig_checklist_header = "No checklist options selected"

        # Create residuals chart
        fig_residuals = create_residuals_normal_dist_chart(df_price_changes, performance_name)
        fig_residual_header = stock_selection + " normal distribution model"

        # Create signal chart
        fig_signal_bar = create_signal_bar(df_price_changes, signal_name)
        fig_signal_bar_header = stock_selection + " momentum signal"

        # Create volume chart
        fig_volume = create_volume_chart(df_price_changes)
        fig_volume_header = stock_selection + " volume chart"

        # Get buy/sell signal table
        round_signal_cols = {'Close': 3, signal_name: 3}
        fig_buysell_signal_table = df_price_changes[["Date", "Close", signal_name]].dropna()
        fig_buysell_signal_table = fig_buysell_signal_table.round(round_signal_cols)
        fig_buysell_signal_table_data = fig_buysell_signal_table.to_dict("records")
        signal_table_header = stock_selection + " share price & daily momentum signal"

        # Get buy/sell returns and table data
        round_perf_cols = {'Buy Return': 3, 'Sell Return': 3}
        buy_av, sell_av = get_buysell_return(df_price_changes, performance_name, "next_1d")
        fig_buysell_table = get_yearly_buysell_return(df_price_changes, performance_name, "next_1d")
        fig_buysell_table = fig_buysell_table.round(round_perf_cols)
        fig_buysell_perf_table_data = fig_buysell_table.to_dict("records")
        perf_table_header = stock_selection + " daily return of buy/sell signal"

        # Create buysell bar chart
        fig_bar_return = create_buysell_bar_chart(buy_av, sell_av)
        fig_bar_header = stock_selection + " buy/sell return comparison"

        net_gain = buy_av - sell_av
        if net_gain > 0:
            profit_class = "PROFITABLE"
        elif net_gain == 0:
            profit_class = "neutral"
        else:
            profit_class = "UNPROFITABLE"

        investment_conclusion = (stock_selection + " momentum strategy is " +
                                 profit_class + " because average BUY exceed SELL return by " +
                                 str(round(net_gain, 1)) + "%")

    signal_columnDefs = [
        {
            "field": "Date",
            "headerName": "Date",
            "flex": 4
        },
        {
            "field": "Close",
            "headerName": "Close Price",
            "flex": 3,
            "cellStyle": {"textAlign": "center"},
        },
        {
            "field": signal_name,
            "headerName": "Signal",
            "flex": 3,
            "cellStyle": {"textAlign": "center"},
        },
    ]

    # Return all figures
    return (
        fig_checklist,
        fig_checklist_header,
        fig_volume,
        fig_volume_header,
        fig_signal_bar_header,
        fig_signal_bar,
        fig_residuals,
        fig_residual_header,
        signal_columnDefs,
        fig_buysell_signal_table_data,
        signal_table_header,
        fig_buysell_perf_table_data,
        perf_table_header,
        fig_scatter_mom,
        fig_scatter_header,
        fig_bar_return,
        fig_bar_header,
        investment_conclusion
    )


if __name__ == "__main__":
    app.run_server(debug=True)
