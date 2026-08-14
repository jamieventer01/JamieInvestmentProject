from dash import dcc, html, Dash
import dash_ag_grid as dag
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
from Project_constants import TICKERS

app = Dash(__name__, external_stylesheets=[dbc.themes.SLATE, dbc.icons.BOOTSTRAP])

default_fig = go.Figure()
default_fig.update_layout(
    template="plotly_dark",  # dark theme
)

# The layout function
def app_layout():
    return html.Div(
        id="parent",
        children=[
            html.H1(
                "MOMENTUM PROJECT",
                style={"textAlign": "center", "marginTop": 20, "marginBottom": 20},
            ),
            dbc.Row(
                [
                    dbc.Col(html.Label("Select Stock:", className="text-light"), width="auto"),
                    dbc.Col(
                        dcc.Dropdown(
                            id="ticker_select",
                            options=[
                                {"label": name, "value": name} for name in TICKERS
                            ],
                            value=TICKERS[0],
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
                                dbc.CardBody(
                                    [
                                        dbc.Row(
                                            [
                                                dbc.Col(html.Label("Select Momentum Signal:",
                                                               className="text-light"), width="auto"),
                                                dbc.Col(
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
                                                    width=2
                                                ),
                                            ],
                                        ),
                                        html.Br(),
                                        dbc.Row(
                                            [
                                                dbc.Col(
                                                    dbc.Card(
                                                        [
                                                            dcc.Checklist(
                                                                id="outlier_checkbox",
                                                                options=['  Trim outliers'],
                                                                value=[]
                                                            ),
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
                                                        [
                                                            dbc.CardHeader(id="signal_table_header"),
                                                            dbc.CardBody(
                                                                dag.AgGrid(
                                                                    id="momentum_signal_table",
                                                                    rowData=[],
                                                                    defaultColDef={
                                                                        "sortable": True,
                                                                        "filter": True,
                                                                        "resizable": True,
                                                                    },
                                                                    className="ag-theme-alpine",
                                                                    style={
                                                                        "height": "450px",
                                                                        "width": "100%",
                                                                    },
                                                                ),
                                                            ),
                                                        ],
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
                                dbc.CardBody(
                                    [
                                        dbc.Row(
                                            [
                                                dbc.Col(html.Label("Select Momentum Signal:",
                                                           className="text-light"), width="auto"),

                                                dbc.Col(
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
                                                    width=2
                                                ),
                                            ],
                                        ),
                                        html.Br(),
                                        dbc.Row(
                                            [
                                                dbc.Row(
                                                    dbc.Container(
                                                        dbc.Alert(
                                                            id="conclusion_text",
                                                            color="dark",
                                                            style={
                                                                "width": "100%",
                                                                "border": "2px solid black",
                                                                "text-align": "center",
                                                                "font-size": "20px",
                                                            },
                                                        ),
                                                        fluid=True,
                                                    ),
                                                ),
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
                                                        [
                                                            dbc.CardHeader(id="perf_table_header"),
                                                            dbc.CardBody(
                                                                dag.AgGrid(
                                                                    id="mean_buysell_returns",
                                                                    rowData=[],
                                                                    columnDefs=[
                                                                        {
                                                                            "field": "Date",
                                                                            "headerName": "Date",
                                                                            "flex": 4
                                                                        },
                                                                        {
                                                                            "field": "Buy Return",
                                                                            "headerName": "Buy Return",
                                                                            "flex": 3,
                                                                            "cellStyle": {"textAlign": "center"},
                                                                        },
                                                                        {
                                                                            "field": "Sell Return",
                                                                            "headerName": "Sell Return",
                                                                            "flex": 3,
                                                                            "cellStyle": {"textAlign": "center"},
                                                                        },
                                                                    ],
                                                                    defaultColDef={
                                                                        "sortable": True,
                                                                        "filter": True,
                                                                        "resizable": True,
                                                                    },
                                                                    className="ag-theme-alpine",
                                                                    style={
                                                                        "height": "450px",
                                                                        "width": "100%",
                                                                    },
                                                                ),
                                                            ),
                                                        ],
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


app.layout = app_layout

if __name__ == "__main__":
    app.run_server(debug=True)
