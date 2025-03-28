import plotly.graph_objects as go
import numpy as np
import plotly.express as px
import pandas as pd
from dash_bootstrap_templates import load_figure_template
from scipy.stats import linregress, norm

# This function generates a scatter plot of trading volume over time
def create_volume_chart(df):

    x = df["Date"]
    y = df["Volume"]

    data = go.Scatter(
        x=x,
        y=y,
        mode="markers",
        marker={"color": "grey", "colorscale": "rainbow", "size": 2},
    )

    layout = dict(
        plot_bgcolor=load_figure_template("SLATE"),
        yaxis_title="Volume",
        margin=dict(t=0, b=0, r=0, l=0, pad=0),
        xaxis=dict(showgrid=True, zeroline=True, mirror=True, linecolor="gray"),
        yaxis=dict(showgrid=True, zeroline=True, mirror=True, linecolor="gray"),
    )

    fig_volume = go.Figure(data=data, layout=layout)

    return fig_volume


# This function generates a scatter plot of closing prices over time


# This function generates a line chart based on user-selected checklist items, plotting their values over time.
def create_checklist_chart(df):

    checklist_select = ["Close", "Open", "High", "Low"]
    checklist_and_year = ["Date"] + checklist_select
    df_filtered_stock_data = df[df[checklist_and_year] != 0].dropna(
        subset=checklist_and_year
    )

    fig = go.Figure()

    for trace in checklist_select:
        fig.add_trace(
            go.Scatter(
                x=df_filtered_stock_data["Date"],
                y=df_filtered_stock_data[trace],
                mode="lines",
                name=trace,
            )
        )

    fig.update_layout(
        yaxis_title="Stock Prices, USD",
        plot_bgcolor=load_figure_template("SLATE"),
        margin=dict(t=0, b=0, r=0, l=0, pad=0),
        xaxis=dict(
            showgrid=True,
            zeroline=True,
            mirror=True,
            linecolor="gray",
            rangeselector=dict(
                buttons=list([
                    dict(count=1,
                         label="1m",
                         step="month",
                         stepmode="backward"),
                    dict(count=6,
                         label="6m",
                         step="month",
                         stepmode="backward"),
                    dict(count=1,
                         label="YTD",
                         step="year",
                         stepmode="todate"),
                    dict(count=1,
                         label="1y",
                         step="year",
                         stepmode="backward"),
                    dict(step="all")
                ])
            ),
            rangeslider=dict(
                visible=True
            ),
            type="date"
        ),
        yaxis=dict(showgrid=True, zeroline=True, mirror=True, linecolor="gray")
    )

    return fig


# Creates a bar chart comparing the average returns of buy and sell signals
def create_buysell_bar_chart(buy_av, sell_av):
    # Create a DataFrame with buy and sell returns
    df = pd.DataFrame({"Signal": ["Buy", "Sell"], "Return": [buy_av, sell_av]})

    # Create a bar chart using Plotly
    fig = px.bar(
        df,
        x="Signal",
        y="Return",
        # title="Buy vs Sell Returns",
        labels={"Return": "Average Return"},
        color="Signal",
        text="Return",
    )

    fig.update_layout(
        plot_bgcolor = load_figure_template("SLATE"),
        margin=dict(t=0, b=0, r=0, l=0, pad=0)
    )

    return fig


# Momentum signal vs Next day return on signal chart.
# If slope +ve, for a +ve signal you get a +ve return.
# If slope is 0 there is no relationship between signal and return
def create_momentum_scatter(df, mom_name):

    if mom_name == "buysell_60d":
        x_name = "prev_60d"
    elif mom_name == "buysell_20d":
        x_name = "prev_20d"
    elif mom_name == "buysell_5d":
        x_name = "prev_5d"

    valid_data = df[[x_name, "next_1d"]].dropna()  # Remove rows with NaNs
    x = valid_data[x_name]
    y = valid_data["next_1d"]

    # create regression line
    slope, intercept, r_value, p_value, std_err = linregress(x, y)

    data = go.Scatter(
        x=x,
        y=y,
        mode="markers",
        marker={"color": "grey", "colorscale": "rainbow", "size": 2},
    )

    regression_trace = go.Scatter(
        x=np.sort(x),  # Sort x values for a smooth line
        y=slope * np.sort(x) + intercept,  # Corresponding y values
        mode="lines",
        line=dict(color="yellow", width=2),
        name="Regression Line",
        showlegend=False
    )

    fig = go.Figure()
    fig.add_trace(data)
    fig.add_trace(regression_trace)

    # Adds annotation with regression values
    fig.add_annotation(
        x=max(x),  # Position annotation near max x
        y=max(y),  # Position annotation near max y
        text=f"Slope: {slope:.4f}<br>Intercept: {intercept:.4f}<br>R-value: {r_value:.4f}<br>P-value: {p_value:.4f}<br>SEE: {std_err:.4f}",
        showarrow=False,
        font=dict(size=12, color="black"),
        align="left",
        bordercolor="black",
        borderwidth=1,
        bgcolor="white",
    )
    # Update layout
    fig.update_layout(
        # title="Scatter Plot with Regression Line",
        xaxis_title=x_name,
        yaxis_title="next_1d",
        plot_bgcolor=load_figure_template("SLATE"),
        margin=dict(t=0, b=0, r=0, l=0, pad=0),

    )

    return fig


# This function creates a histogram of residuals from a linear regression model
# and overlays a normal distribution curve to visually assess how well the residuals follow a normal distribution.
def create_residuals_normal_dist_chart(df, mom_name):

    mom_map = {
        "buysell_60d": "prev_60d",
        "buysell_20d": "prev_20d",
        "buysell_5d": "prev_5d"
    }

    if mom_name not in mom_map:
        raise ValueError("Invalid mom_name provided")

    x_name = mom_map[mom_name]

    # Filtering of valid data
    valid_data = df[[x_name, "next_1d"]].dropna()
    valid_data = valid_data.loc[(valid_data[x_name] != 0) | (valid_data["next_1d"] != 0)]

    x = valid_data[x_name]
    y = valid_data["next_1d"]

    # Perform linear regression
    slope, intercept, r_value, p_value, std_err = linregress(x, y)
    y_pred = (slope * x) + intercept
    residuals = y - y_pred

    # residuals.to_csv("//Users/jamieventer/residuals.csv")

    # Removing outliers using IQR
    q1, q3 = np.percentile(residuals, [25, 75])
    iqr = q3 - q1
    lower_bound, upper_bound = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    res_trunc = residuals[(residuals > lower_bound) & (residuals < upper_bound)]

    num_bins = 30
    bin_size = (res_trunc.max() - res_trunc.min()) / num_bins

    # Create histogram
    fig = px.histogram(
        res_trunc,
        labels={"value": "Residuals"},
        color_discrete_sequence=["skyblue"],
        opacity=0.75
    )
    fig.update_traces(xbins=dict(start=res_trunc.min(), end=res_trunc.max(), size=bin_size))

    # Fit and plot normal distribution
    mean, std_dev = norm.fit(res_trunc)
    x_vals = np.linspace(res_trunc.min(), res_trunc.max(), 100)
    p = norm.pdf(x_vals, mean, std_dev) * len(res_trunc) * bin_size

    fig.add_trace(
        go.Scatter(
            x=x_vals,
            y=p,
            mode="lines",
            name="Normal Distribution Fit",
            line=dict(color="grey", width=2),
        )
    )

    fig.update_layout(
        # title="Histogram of Residuals with Normal Distribution Fit",
        xaxis_title="Residuals",
        yaxis_title="Frequency",
        bargap=0.05,
        plot_bgcolor=load_figure_template("SLATE"),
        margin=dict(t=0, b=0, r=0, l=0, pad=0),
    )

    return fig


def create_signal_bar(df, mom_name):

    valid_signal_data = df[["Date", mom_name]].dropna()  # Remove rows with NaNs

    x = valid_signal_data["Date"]
    y = valid_signal_data[mom_name]

    # create bar chart
    data = go.Bar(
        x=x,
        y=y,
        # mode="markers",
        marker={"color": "green"},
    )

    signal_mean = valid_signal_data[mom_name].mean()
    signal_sd = valid_signal_data[mom_name].std()
    top_limit = signal_mean + (2 * signal_sd)
    bottom_limit = signal_mean - (2 * signal_sd)

    top_line = [top_limit] * len(x)
    bottom_line = [bottom_limit] * len(x)

    limit_top_trace = go.Scatter(
        x=x,  # Sort x values for a smooth line
        y=top_line,  # Corresponding y values
        mode="lines",
        line=dict(color="red", width=2),
        name="Top bound",
        showlegend=False
    )

    limit_bottom_trace = go.Scatter(
        x=x,  # Sort x values for a smooth line
        y=bottom_line,  # Corresponding y values
        mode="lines",
        line=dict(color="red", width=2),
        name="Bottom bound",
        showlegend=False
    )

    fig = go.Figure()
    fig.add_trace(data)
    fig.add_trace(limit_top_trace)
    fig.add_trace(limit_bottom_trace)

    # Update layout
    fig.update_layout(
        # title="Scatter Plot with Regression Line",
        yaxis_title="Momentum signal",
        plot_bgcolor=load_figure_template("SLATE"),
        margin=dict(t=0, b=0, r=0, l=0, pad=0),
    )

    return fig


