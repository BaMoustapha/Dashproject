import pandas as pd
import dash
from dash import html, dcc, Dash, Input, Output
import plotly.express as px
from dash import dash_table

# Chargement et preparation des donnees
df = pd.read_csv("data/sampleDataLogistique.csv")
df["order_date_(DateOrders)"] = pd.to_datetime(df["order_date_(DateOrders)"])
df["shipping_date_(DateOrders)"] = pd.to_datetime(df["shipping_date_(DateOrders)"])
df["YearMonth"] = df["order_date_(DateOrders)"].dt.to_period('M').astype(str)

# App Dash
app = Dash(__name__)

app.layout = html.Div([
    html.Div([html.H1("Dashboard Logistique", style={"color": "#B8860B", "textAlign": "center"})],
             style={"backgroundColor": "#F5F5DC", "padding": "20px"}),

    html.Div([
        dcc.Dropdown(id="pays",
                     options=[{"label": x, "value": x} for x in df["Order_Country"].unique()],
                     placeholder="Pays", style={"width": "150px", "margin": "5px"}),
        dcc.Dropdown(id="Type",
                     options=[{"label": x, "value": x} for x in df["Type"].unique()],
                     placeholder="Type", style={"width": "150px", "margin": "5px"}),
        dcc.Dropdown(id="Shipping_Mode",
                     options=[{"label": x, "value": x} for x in df["Shipping_Mode"].unique()],
                     placeholder="Mode livraison", style={"width": "150px", "margin": "5px"}),
        dcc.Dropdown(id="Order_Status",
                     options=[{"label": x, "value": x} for x in df["Order_Status"].unique()],
                     placeholder="Statut commande", style={"width": "150px", "margin": "5px"}),
        dcc.DatePickerRange(
            id='date_range',
            min_date_allowed=df["order_date_(DateOrders)"].min(),
            max_date_allowed=df["order_date_(DateOrders)"].max(),
            start_date=df["order_date_(DateOrders)"].min(),
            end_date=df["order_date_(DateOrders)"].max(),
            display_format='YYYY-MM-DD',
            style={"margin": "5px"}
        )
    ], style={"display": "flex", "justifyContent": "center", "flexWrap": "wrap", "marginBottom": "30px"}),

    html.Div(id='kpi-cards', style={"display": "flex", "justifyContent": "center", "flexWrap": "wrap", "marginBottom": "30px"}),

    html.Div([
        html.Div([dcc.Graph(id='fig-marche')], style={"width": "48%", "display": "inline-block", "margin": "1%"}),
        html.Div([dcc.Graph(id='fig-segment')], style={"width": "48%", "display": "inline-block", "margin": "1%"})
    ]),

    html.Div([dash_table.DataTable(id='product-table',
                                   columns=[
                                       {"name": "Product_Name", "id": "Product_Name"},
                                       {"name": "Order_Id", "id": "Order_Id"},
                                       {"name": "Order_Item_Quantity", "id": "Order_Item_Quantity"},
                                       {"name": "Order_Item_Total", "id": "Order_Item_Total"},
                                       {"name": "Days_for_shipping_(real)", "id": "Days_for_shipping_(real)"},
                                       {"name": "Days_for_shipment_(scheduled)", "id": "Days_for_shipment_(scheduled)"}
                                   ],
                                   style_table={'overflowX': 'auto'},
                                   style_cell={'textAlign': 'left', 'padding': '5px'},
                                   style_header={
                                       'backgroundColor': '#B8860B',
                                       'fontWeight': 'bold',
                                       'color': 'white'
                                   },
                                   page_size=10)])
])

@app.callback(
    [Output('kpi-cards', 'children'),
     Output('fig-marche', 'figure'),
     Output('fig-segment', 'figure'),
     Output('product-table', 'data')],
    [Input('pays', 'value'),
     Input('Type', 'value'),
     Input('Shipping_Mode', 'value'),
     Input('Order_Status', 'value'),
     Input('date_range', 'start_date'),
     Input('date_range', 'end_date')]
)
def update_dashboard(pays, type_val, shipping_mode, status, start_date, end_date):
    dff = df.copy()
    if pays:
        dff = dff[dff['Order_Country'] == pays]
    if type_val:
        dff = dff[dff['Type'] == type_val]
    if shipping_mode:
        dff = dff[dff['Shipping_Mode'] == shipping_mode]
    if status:
        dff = dff[dff['Order_Status'] == status]
    if start_date and end_date:
        dff = dff[(dff["order_date_(DateOrders)"] >= start_date) & (dff["order_date_(DateOrders)"] <= end_date)]

    nb_produits = dff["Order_Item_Id"].nunique()
    nb_commandes = dff["Order_Id"].nunique()
    delai_livraison_moyen = dff["Days_for_shipping_(real)"].mean()
    livraison_temps = dff[dff["Delivery_Status"].isin(['Advance shipping', 'Shipping on time'])]["Order_Id"].nunique()
    livraison_retard = dff[dff["Delivery_Status"] == 'Late delivery']["Order_Id"].nunique()
    taux_service = (livraison_temps / nb_commandes) * 100 if nb_commandes != 0 else 0

    kpis = [
        html.Div([html.H3("# Produits", style={"color": "#B8860B"}), html.H2(f"{nb_produits:,}")],
                 style={"backgroundColor": "white", "padding": "20px", "margin": "10px", "borderRadius": "10px",
                        "boxShadow": "0 4px 6px rgba(0,0,0,0.1)", "textAlign": "center", "width": "150px"}),
        html.Div([html.H3("# Commandes", style={"color": "#B8860B"}), html.H2(f"{nb_commandes:,}")],
                 style={"backgroundColor": "white", "padding": "20px", "margin": "10px", "borderRadius": "10px",
                        "boxShadow": "0 4px 6px rgba(0,0,0,0.1)", "textAlign": "center", "width": "150px"}),
        html.Div([html.H3("Délai moyen", style={"color": "#B8860B"}), html.H2(f"{delai_livraison_moyen:.2f}")],
                 style={"backgroundColor": "white", "padding": "20px", "margin": "10px", "borderRadius": "10px",
                        "boxShadow": "0 4px 6px rgba(0,0,0,0.1)", "textAlign": "center", "width": "150px"}),
        html.Div([html.H3("Taux service", style={"color": "#B8860B"}), html.H2(f"{taux_service:.2f}%")],
                 style={"backgroundColor": "white", "padding": "20px", "margin": "10px", "borderRadius": "10px",
                        "boxShadow": "0 4px 6px rgba(0,0,0,0.1)", "textAlign": "center", "width": "150px"}),
        html.Div([html.H3("Livraisons à temps", style={"color": "#B8860B"}), html.H2(f"{livraison_temps:,}")],
                 style={"backgroundColor": "white", "padding": "20px", "margin": "10px", "borderRadius": "10px",
                        "boxShadow": "0 4px 6px rgba(0,0,0,0.1)", "textAlign": "center", "width": "150px"}),
        html.Div([html.H3("Livraisons en retard", style={"color": "#B8860B"}), html.H2(f"{livraison_retard:,}")],
                 style={"backgroundColor": "white", "padding": "20px", "margin": "10px", "borderRadius": "10px",
                        "boxShadow": "0 4px 6px rgba(0,0,0,0.1)", "textAlign": "center", "width": "150px"})
    ]

    commandes_par_marche = dff.groupby("Market")["Order_Id"].nunique().sort_values(ascending=False)
    fig_marche = px.bar(x=commandes_par_marche.index, y=commandes_par_marche.values,
                        title="# Commandes par Market", labels={'x': 'Market', 'y': '# Commandes'},
                        color_discrete_sequence=['#B8860B'])

    segment_clients = dff.groupby("Customer_Segment")["Order_Id"].nunique()
    segment_pct = (segment_clients / segment_clients.sum()) * 100
    fig_segment = px.pie(values=segment_pct.values, names=segment_pct.index,
                         title="Total commande par segment de clients",
                         color_discrete_sequence=['#DAA520', '#B8860B', '#F0E68C'])
    fig_segment.update_traces(textposition='inside', textinfo='percent+label')

    top_produits = dff.groupby("Product_Name").agg({
        "Order_Id": "nunique",
        "Order_Item_Quantity": "sum",
        "Order_Item_Total": "sum",
        "Days_for_shipping_(real)": "mean",
        "Days_for_shipment_(scheduled)": "mean"
    }).reset_index().round(2).sort_values("Order_Item_Total", ascending=False).head(10)

    return kpis, fig_marche, fig_segment, top_produits.to_dict('records')

if __name__ == "__main__":
    app.run(debug=True)
