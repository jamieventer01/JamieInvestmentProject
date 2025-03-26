from dash import dcc, html, Dash
import dash_ag_grid as dag
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
#from main import sp500_tickers
app = Dash(__name__, external_stylesheets=[dbc.themes.SLATE, dbc.icons.BOOTSTRAP])

# app = Dash(__name__, external_stylesheets=[dbc.icons.BOOTSTRAP])
# app = Dash(__name__)


default_fig = go.Figure()
default_fig.update_layout(
    template="plotly_dark",  # Ensures dark theme is applied
    paper_bgcolor="rgba(0,0,0,0)",  # Matches dbc.SLATE background
    plot_bgcolor="rgba(0,0,0,0)",
)

# Define the layout function
def app_layout():
    return html.Div(
        id="parent",
        children=[
            html.H1(
                id="Stock Graphs",
                style={"textAlign": "center", "marginTop": 40, "marginBottom": 40},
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
                        dbc.Card(
                            [
                                dbc.CardHeader("DESCRIPTIVE CHARTS"),
                                dbc.CardBody(
                                    [
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(
                                                                id="checklist_plot_header"
                                                            ),
                                                            dbc.CardBody(
                                                                dbc.Row(
                                                                    [
                                                                        dbc.Col(
                                                                            dcc.Graph(
                                                                                id="checklist_plot"
                                                                            ),
                                                                            width=9,
                                                                        ),
                                                                        dbc.Col(
                                                                            dbc.Card(
                                                                                [
                                                                                    dbc.Col(
                                                                                        [
                                                                                            dbc.Label(
                                                                                                "CheckList"
                                                                                            ),
                                                                                            dcc.Checklist(
                                                                                                id="checklist_select",
                                                                                                options=[
                                                                                                    {
                                                                                                        "label": col.capitalize(),
                                                                                                        "value": col,
                                                                                                    }
                                                                                                    for col in [
                                                                                                        "Open",
                                                                                                        "High",
                                                                                                        "Low",
                                                                                                        "Close",
                                                                                                    ]
                                                                                                ],
                                                                                                value=[
                                                                                                    "Open"
                                                                                                ],
                                                                                                style={
                                                                                                    "color": "white"
                                                                                                },
                                                                                                labelStyle={
                                                                                                    "display": "inline-block",
                                                                                                    "width": "12em",
                                                                                                    "line-height": "0.5em",
                                                                                                },
                                                                                            ),
                                                                                        ],
                                                                                        width=12,
                                                                                    ),
                                                                                ],
                                                                                body=True,
                                                                                style={
                                                                                    "font-size": "large"
                                                                                },
                                                                            ),
                                                                            width=3,
                                                                        ),
                                                                    ],
                                                                ),
                                                            ),
                                                        ],
                                                    ),
                                                    width=6,
                                                ),
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(id="volume_header"),
                                                            dbc.CardBody(
                                                                dcc.Graph(id="volume_chart")
                                                            ),
                                                        ],
                                                        style={"padding": "0px", "margin": "0px"},
                                                    ),
                                                    width=6,
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        label="Stock Description",
                    ),
                    dbc.Tab(
                        dbc.Card(
                            [
                                dbc.CardHeader("MOMENTUM SIGNAL"),
                                dbc.CardBody(
                                    [
                                        dbc.Row(
                                            dcc.Dropdown(
                                                id="signal_select",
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
                                                    width=6,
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
                                                        ]
                                                    ),
                                                    width=6,
                                                ),
                                            ],
                                        ),
                                        html.Br(),
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dbc.CardHeader(id="buysell_header"),
                                                            dbc.CardBody(
                                                                dcc.Graph(id="bar_buysell_return")
                                                            ),
                                                        ]
                                                    ),
                                                    width=6,
                                                ),
                                                dbc.Col(
                                                    dbc.Card(
                                                        dag.AgGrid(
                                                            id="Mean_buysell_returns",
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
                                                                "height": "300px",
                                                                "width": "100%",
                                                            },
                                                        )
                                                    ),
                                                    width=6,
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        label="Momentum",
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
