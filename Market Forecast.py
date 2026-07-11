import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import pandas as pd
import numpy as np

def generate_ev_data():
    years = list(range(2018, 2031))
    regions = ['North America', 'Europe', 'China', 'Rest of World']
    
    data = []
    np.random.seed(42)
    
    for region in regions:
        base_sales = 200000 if region == 'North America' else 300000 if region == 'Europe' else 500000 if region == 'China' else 50000
        growth_rate = 1.25 if region == 'China' else 1.20 if region == 'Europe' else 1.18 if region == 'North America' else 1.15
        
        for year in years:
            sales = base_sales * (growth_rate ** (year - 2018)) * np.random.uniform(0.95, 1.05)
            
            if year >= 2026:
                policy_impact = "High Subsidy & Mandates"
                status = "Forecast"
            else:
                policy_impact = "Standard Incentives" if year > 2020 else "Early Adoption Support"
                status = "Historical"
                
            data.append({
                "Year": year,
                "Region": region,
                "Sales": int(sales),
                "Policy_Impact": policy_impact,
                "Status": status
            })
            
    return pd.DataFrame(data)

df = generate_ev_data()

app = dash.Dash(__name__)

app.layout = html.Div(style={'fontFamily': 'Arial, sans-serif', 'padding': '20px', 'backgroundColor': '#f9f9f9'}, children=[
    html.H1("Global EV Market Forecast Dashboard", style={'textAlign': 'center', 'color': '#2c3e50'}),
    html.P("Interactive visualization tracking historical sales and future adoption trends.", style={'textAlign': 'center', 'color': '#7f8c8d'}),
    
    html.Hr(),
    
    html.Div(style={'width': '30%', 'margin': '0 auto', 'padding': '10px'}, children=[
        html.Label("Select Region to Filter:", style={'fontWeight': 'bold', 'color': '#34495e'}),
        dcc.Dropdown(
            id='region-dropdown',
            options=[{'label': 'All Regions', 'value': 'All'}] + [{'label': i, 'value': i} for i in df['Region'].unique()],
            value='All',
            clearable=False
        )
    ]),
    
    html.Div(style={'display': 'flex', 'flexWrap': 'wrap', 'justifyContent': 'space-around', 'marginTop': '20px'}, children=[
        html.Div(style={'width': '48%', 'backgroundColor': '#fff', 'padding': '15px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'}, children=[
            dcc.Graph(id='sales-trend-graph')
        ]),
        html.Div(style={'width': '48%', 'backgroundColor': '#fff', 'padding': '15px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'}, children=[
            dcc.Graph(id='regional-share-graph')
        ])
    ]),
    
    html.Div(style={'marginTop': '30px', 'backgroundColor': '#fff', 'padding': '20px', 'borderRadius': '8px', 'boxShadow': '0 2px 4px rgba(0,0,0,0.1)'}, children=[
        html.H3("Policy & Market Status Overview", style={'color': '#2c3e50', 'marginTop': '0'}),
        dcc.Graph(id='policy-scatter-graph')
    ])
])

@app.callback(
    [Output('sales-trend-graph', 'figure'),
     Output('regional-share-graph', 'figure'),
     Output('policy-scatter-graph', 'figure')],
    [Input('region-dropdown', 'value')]
)
def update_graphs(selected_region):
    if selected_region == 'All':
        filtered_df = df
        title_suffix = "Global"
    else:
        filtered_df = df[df['Region'] == selected_region]
        title_suffix = selected_region

    trend_fig = px.line(
        filtered_df.groupby('Year')['Sales'].sum().reset_index(),
        x='Year', y='Sales',
        title=f"EV Sales Progression & Forecast ({title_suffix})",
        labels={'Sales': 'Total Units Sold', 'Year': 'Year'},
        markers=True
    )
    trend_fig.add_vrect(x0=2025.5, x1=2030.5, fillcolor="rgba(46, 204, 113, 0.1)", line_width=0, annotation_text="Forecast Window")
    trend_fig.update_layout(transition_duration=500)

    share_fig = px.pie(
        filtered_df[filtered_df['Year'] == 2030],
        values='Sales', names='Region' if selected_region == 'All' else 'Status',
        title=f"Market Distribution Target by 2030 ({title_suffix})",
        hole=0.4
    )
    share_fig.update_layout(transition_duration=500)

    scatter_fig = px.scatter(
        filtered_df,
        x='Year', y='Sales', color='Region', size='Sales', hover_data=['Policy_Impact', 'Status'],
        title=f"Market Density Analysis matched against Policy Frameworks ({title_suffix})",
        labels={'Sales': 'Volume Performance'}
    )
    scatter_fig.update_layout(transition_duration=500)

    return trend_fig, share_fig, scatter_fig

if __name__ == '__main__':
    app.run(debug=True)