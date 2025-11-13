import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import yfinance as yf
import pandas as pd
import dash_bootstrap_components as dbc  # NEW! Import bootstrap components

# Define Stocks
STOCK_TICKERS = {
    'AAPL': 'Apple Inc.',
    'MSFT': 'Microsoft Corp.',
    'GOOGL': 'Alphabet Inc. (Google)',
    'AMZN': 'Amazon.com, Inc.',
    'TSLA': 'Tesla, Inc.',
    'NVDA': 'NVIDIA Corp.'
}

# Initialize the Dash App with an external stylesheet from dash-bootstrap-components
# https://bootswatch.com/
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])
server = app.server

# the App Layout. We create a card for the controls
controls = dbc.Card(
    [
        html.H4("Controls", className="card-title"),
        html.Hr(),
        dbc.Label("Select Stock:"),
        dcc.Dropdown(
            id='stock-dropdown',
            options=[{'label': name, 'value': ticker} for ticker, name in STOCK_TICKERS.items()],
            value='AAPL'  # Default value
        ),
    ],
    body=True,
)

#  We create a card for the company info
info_card = dbc.Card(
    [
        html.H4("Company Information", className="card-title"),
        html.Hr(),
        # This content will be updated by the callback
        dbc.CardBody(id='stock-info-container'),
    ],
    body=True,
    className="mt-3"  # "margin-top 3"
)

# We use dbc.Container for a responsive layout
app.layout = dbc.Container(
    [
        # --- Header Row ---
        dbc.Row(
            dbc.Col(
                html.Div([
                    html.H1("Tech Stock Analysis Dashboard", className="display-3"),
                    html.P(
                        "An interactive dashboard for stock portfolio analysis",
                        className="lead"
                    ),
                ]),
                width=12,
                className="text-center p-4",
            )
        ),

        html.Hr(className="my-2"),

        # --- Main Content Row ---
        dbc.Row(
            [
                # --- Sidebar (Column 1) ---
                dbc.Col(
                    [controls, info_card],  # Stack controls and info card
                    width=12, lg=4  # Full width on small screens, 4/12 on large
                ),

                # --- Main Graph (Column 2) ---
                dbc.Col(
                    dbc.Card(
                        # Graph will be placed here
                        dcc.Graph(id='stock-price-graph'),
                        body=True
                    ),
                    width=12, lg=8,  # Full width on small, 8/12 on large
                    className="mt-3 mt-lg-0"  # Margin top on small screens only
                ),
            ],
            className="p-3"
        ),
    ],
    fluid=True,  # Use the full width of the screen
    className="dbc"  # NEW! Apply bootstrap styling
)


# Callbacks
@app.callback(
    [Output('stock-price-graph', 'figure'),
     Output('stock-info-container', 'children')],  # NEW! Target the CardBody
    [Input('stock-dropdown', 'value')]
)
def update_dashboard(selected_ticker):
    # Fetch data
    ticker = yf.Ticker(selected_ticker)
    hist_df = ticker.history(period="1y")
    info = ticker.info

    # Create the graph
    fig = px.line(
        hist_df,
        x=hist_df.index,
        y="Close",
        title=f"{info.get('longName', selected_ticker)} Closing Price (Last 1Y)"
    )

    # Match graph theme to the app theme
    fig.update_layout(
        template="plotly_dark",  # Use dark theme for the plot
        paper_bgcolor="rgba(0, 0, 0, 0)",  # Make background transparent
        plot_bgcolor="rgba(0, 0, 0, 0)",
        font_color="white"  # Set font to white
    )

    #  Create the info layout using Bootstrap components
    info_layout = [
        html.H5(info.get('longName', 'N/A')),
        html.P(f"Sector: {info.get('sector', 'N/A')}", className="card-text"),
        html.P(f"Industry: {info.get('industry', 'N/A')}", className="card-text"),
        html.P(f"Country: {info.get('country', 'N/A')}", className="card-text"),
        # NEW! Add a styled button link
        dbc.Button("Company Website", href=info.get('website', '#'),
                   color="primary", target="_blank", className="mt-2")
    ]

    # Return the new graph and info
    return fig, info_layout

if __name__ == '__main__':
    app.run(debug=True)