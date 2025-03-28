from dash import dcc, html, Dash
import dash_ag_grid as dag
import dash_bootstrap_components as dbc
import plotly.graph_objects as go

app = Dash(__name__, external_stylesheets=[dbc.themes.SLATE, dbc.icons.BOOTSTRAP])

default_fig = go.Figure()
default_fig.update_layout(
    template="plotly_dark",  # Ensures dark theme is applied
    # paper_bgcolor="rgba(0,0,0,0)",  # Matches dbc.SLATE background
    # plot_bgcolor="rgba(0,0,0,0)",
)

# Define the layout function
def app_layout():
    return html.Div(
        id="parent",
        children=[
            html.H1(
                "MOMENTUM PROJECT",
                # id="Stock Graphs",
                style={"textAlign": "center", "marginTop": 20, "marginBottom": 20},
            ),
            dbc.Row(
                [
                    dbc.Col(html.Label("Select Stock:", className="text-light"), width="auto"),
                    dbc.Col(
                        dcc.Dropdown(
                            id="ticker_select",
                            options=[
                                {"label": name, "value": name} for name in ['AAPL', 'META']
                            ],
                            value="AAPL",
                            # style={"width": "50%"},
                        ),
                        width=2
                    ),
                ],
            ),
            html.Br(),
            dbc.Tabs(
                [
                    dbc.Tab(
                        dbc.Row(
                            [
                                dbc.Col(
                                    dbc.Card(
                                        [
                                            dbc.CardHeader(id="checklist_plot_header"),
                                            dbc.CardBody(
                                                dcc.Graph(id="checklist_plot"),
                                            ),
                                        ],
                                        style={"padding": "0px", "margin": "0px"},
                                    ),
                                    width=6,
                                ),
                                dbc.Col(
                                    dbc.Card(
                                        [
                                            dbc.CardHeader(id="volume_header"),
                                            dbc.CardBody(
                                                dcc.Graph(id="volume_chart"),
                                            ),
                                        ],
                                        style={"padding": "0px", "margin": "0px"},
                                    ),
                                    width=6,
                                ),
                            ],
                        ),
                        label="Stock Description",
                    ),
                    dbc.Tab(
                        dbc.Card(
                            [
                                # dbc.CardHeader("MOMENTUM SIGNAL"),
                                dbc.CardBody(
                                    [
                                        dbc.Row(
                                            dcc.Dropdown(
                                                id="signal_select",
                                                options=[
                                                    "prev_5d",
                                                    "prev_20d",
                                                    "prev_60d",
                                                ],
                                                value="prev_20d",
                                                style={"width": "100%"},
                                            ),
                                        ),
                                        html.Br(),
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(id="signal_bar_header"),
                                                            dbc.CardBody(
                                                                dcc.Graph(id="signal_bar_plot",
                                                                          figure=default_fig)
                                                            ),
                                                        ],
                                                    ),
                                                    width=4,
                                                ),
                                                dbc.Col(
                                                    dbc.Card(
                                                        dag.AgGrid(
                                                            id="momentum_signal_table",
                                                            rowData=[],  # Will be updated dynamically via callback
                                                            columnDefs=[
                                                                {
                                                                    "field": "Date",
                                                                    "headerName": "Date",
                                                                },
                                                                {
                                                                    "field": "Close",
                                                                    "headerName": "Close Price",
                                                                },
                                                                {
                                                                    "field": "prev_20d",
                                                                    "headerName": "Signal",
                                                                },
                                                            ],
                                                            defaultColDef={
                                                                "sortable": True,
                                                                "filter": True,
                                                                "resizable": True,
                                                            },
                                                            className="ag-theme-alpine",
                                                            style={
                                                                "height": "500px",
                                                                "width": "100%",
                                                            },
                                                        )
                                                    ),
                                                    width=4,
                                                ),
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(
                                                                id="residuals_norm_header"
                                                            ),
                                                            dbc.CardBody(
                                                                dcc.Graph(id="residuals_norm_dist")
                                                            ),
                                                        ],
                                                        style={"padding": "0px", "margin": "0px"},
                                                    ),
                                                    width=4,
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        label="Signal",
                    ),
                    dbc.Tab(
                        dbc.Card(
                            [
                                # dbc.CardHeader("MOMENTUM SIGNAL"),
                                dbc.CardBody(
                                    [
                                        dbc.Row(
                                            dcc.Dropdown(
                                                id="performance_select",
                                                options=[
                                                    "buysell_5d",
                                                    "buysell_20d",
                                                    "buysell_60d",
                                                ],
                                                value="buysell_20d",
                                                style={"width": "100%"},
                                            ),
                                        ),
                                        html.Br(),
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(id="scatter_header"),
                                                            dbc.CardBody(
                                                                dcc.Graph(id="scatter_return_plot",
                                                                          figure=default_fig)
                                                            ),
                                                        ],
                                                    ),
                                                    width=4,
                                                ),
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(id="buysell_header"),
                                                            dbc.CardBody(
                                                                dcc.Graph(id="bar_buysell_return")
                                                            ),
                                                        ]
                                                    ),
                                                    width=4,
                                                ),
                                                dbc.Col(
                                                    dbc.Card(
                                                        dag.AgGrid(
                                                            id="mean_buysell_returns",
                                                            rowData=[],  # Will be updated dynamically via callback
                                                            columnDefs=[
                                                                {
                                                                    "field": "Date",
                                                                    "headerName": "Date",
                                                                },
                                                                {
                                                                    "field": "Buy Return",
                                                                    "headerName": "Buy Return",
                                                                },
                                                                {
                                                                    "field": "Sell Return",
                                                                    "headerName": "Sell Return",
                                                                },
                                                            ],
                                                            defaultColDef={
                                                                "sortable": True,
                                                                "filter": True,
                                                                "resizable": True,
                                                            },
                                                            className="ag-theme-alpine",
                                                            style={
                                                                "height": "500px",
                                                                "width": "100%",
                                                            },
                                                        )
                                                    ),
                                                    width=4,
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        label="Performance",
                    ),
                ],
                id="card-tabs",
            ),
        ],
    )


# Set the layout of the app
app.layout = app_layout

if __name__ == "__main__":
    app.run_server(debug=True)
