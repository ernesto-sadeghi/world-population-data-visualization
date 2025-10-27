# app.py
import pandas as pd
import numpy as np
from dash import Dash, dcc, html, Input, Output
import dash_bootstrap_components as dbc
import plotly.express as px

# -------------------
# Load & Clean Data
# -------------------
df = pd.read_csv("population_data.csv")
df.columns = [c.strip() for c in df.columns]

country_col = "Country (or dependency)"
pop_col = "Population 2025"
density_col = "Density (P/Km²)"
fert_col = "Fert. Rate"
share_col = "World Share"
median_age_col = "Median Age"
urban_col = "Urban Pop %"

def to_number(series):
    s = series.astype(str).str.replace(",", "").str.replace("%", "").str.strip()
    return pd.to_numeric(s, errors="coerce")

for c in [pop_col, density_col, fert_col, share_col, median_age_col, urban_col]:
    if c in df.columns:
        df[c] = to_number(df[c])

# -------------------
# App Setup
# -------------------
app = Dash(__name__, external_stylesheets=[dbc.themes.CYBORG])
app.title = "🌍 Global Population — Interactive"

# Utility: metric card
def metric_card(title, value, subtitle=None, color="dark"):
    body_children = [html.H4(value, className="card-title mb-0")]
    if subtitle:
        body_children.append(html.Small(subtitle, className="text-info"))
    return dbc.Card(
        dbc.CardBody([
            html.Small(title.upper(), className=" text-info"),
            html.Div(body_children, className="mt-2")
        ]),
        color=color,
        inverse=True,
        className="h-100 shadow-sm"
    )

# -------------------
# Layout
# -------------------
app.layout = dbc.Container([
    html.H2("🌍 Global Population — Interactive Dashboard", className="text-center text-info my-3"),
    html.P("Explore global population, fertility, and demographic trends.",
           className="text-center text-muted mb-4"),

    dbc.Row(id="cards-row", className="gy-3 mb-3"),

    dbc.Row([
        dbc.Col(dcc.Graph(id="world-map", style={"height": "550px"}), md=12)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col([
            html.Label("Select Country/Countries", className="text-light fw-bold"),
            dcc.Dropdown(
                id="country-dropdown",
                options=[{"label": c, "value": c} for c in sorted(df[country_col].dropna().unique())],
                multi=True,
                placeholder="Type or select countries..."
            ),
        ], md=4),
        dbc.Col(html.Div(id="selection-summary", className="text-end text-muted align-self-center"), md=8)
    ], className="mb-4"),

    dbc.Row([
        dbc.Col(dcc.Graph(id="bar-top", style={"height": "420px"}), md=6),
        dbc.Col(dcc.Graph(id="scatter-fert-density", style={"height": "420px"}), md=6),
    ], className="mb-4 bg-white"),

    # NEW ROW: Median Age Visualization
    dbc.Row([
        dbc.Col(dcc.Graph(id="median-age-chart", style={"height": "400px"}), md=12),
    ], className="mb-4 bg-white"),

    html.Footer("Developed by Erfan Sadeghi — Data: population_data.csv",
                className="text-center text-muted mt-4 mb-2")
], fluid=True)


# # -------------------
# # Callbacks
# # -------------------
# @app.callback(
#     Output("selection-summary", "children"),
#     Output("cards-row", "children"),
#     Output("world-map", "figure"),
#     Output("bar-top", "figure"),
#     Output("scatter-fert-density", "figure"),
#     Output("median-age-chart", "figure"),
#     Input("country-dropdown", "value"),
# )
# def update_all(selected_countries):
#     dff = df[df[country_col].isin(selected_countries)] if selected_countries else df

#     # Summary
#     summary = f"Selected: {', '.join(selected_countries[:8])}" if selected_countries else "Viewing: Global (all countries)"

#     # Cards
#     total_pop = f"{int(dff[pop_col].sum()):,}"
#     largest = dff.loc[dff[pop_col].idxmax()][country_col] if not dff.empty else "N/A"
#     largest_pop = int(dff[pop_col].max()) if not dff.empty else 0
#     avg_density = round(dff[density_col].mean(), 2)
#     median_age = round(dff[median_age_col].median(), 1)
#     avg_urban = round(dff[urban_col].mean(), 1)

#     cards = [
#         dbc.Col(metric_card("Total Population", total_pop, "Sum of selection"), md=3),
#         dbc.Col(metric_card("Largest Country", f"{largest} — {largest_pop:,}", "by population"), md=3),
#         dbc.Col(metric_card("Avg Density", f"{avg_density}", "people/km²"), md=2),
#         dbc.Col(metric_card("Median Age", f"{median_age}", "years"), md=2),
#         dbc.Col(metric_card("Urban Population", f"{avg_urban}%", "average %"), md=2),
#     ]

#     # World Map
#     map_fig = px.choropleth(
#         df, locations=country_col, locationmode="country names",
#         color=pop_col, hover_name=country_col,
#         color_continuous_scale="Viridis", title="🗺️ World Population (2025)"
#     )
#     map_fig.update_geos(showcoastlines=True, projection_type="natural earth")
#     map_fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))

#     # Bar Chart: Top 15
#     top_df = df.nlargest(15, pop_col)
#     bar_fig = px.bar(top_df, x=country_col, y=pop_col, color=pop_col,
#                      title="🏙️ Top 15 Most Populous Countries (2025)", text_auto=".2s")
#     bar_fig.update_layout(xaxis_tickangle=-45, paper_bgcolor="rgba(0,0,0,0)")

#     # Scatter: Density vs Fertility
#     scatter_fig = px.scatter(
#         df, x=density_col, y=fert_col, size=pop_col, color=median_age_col,
#         hover_name=country_col, color_continuous_scale="Plasma",
#         title="👶 Fertility Rate vs Population Density (colored by Median Age)"
#     )
#     scatter_fig.update_xaxes(type="log", title="Density (log scale)")
#     scatter_fig.update_yaxes(title="Fertility Rate")

#     # NEW — Median Age Plot
#     median_df = df.nlargest(20, median_age_col)
#     median_fig = px.bar(
#         median_df, x=country_col, y=median_age_col, color=median_age_col,
#         color_continuous_scale="plasma",
#         title="📊 Countries with Highest Median Age (2025)"
#     )
#     median_fig.update_layout(
#         xaxis_tickangle=-45,
#         paper_bgcolor="rgba(0,0,0,0)",
#         plot_bgcolor="rgba(0,0,0,0)",
#         margin=dict(t=50, b=100)
#     )

#     return summary, cards, map_fig, bar_fig, scatter_fig, median_fig


@app.callback(
    Output("selection-summary", "children"),
    Output("cards-row", "children"),
    Output("world-map", "figure"),
    Output("bar-top", "figure"),
    Output("scatter-fert-density", "figure"),
    Output("median-age-chart", "figure"),
    Input("country-dropdown", "value"),
)
def update_all(selected_countries):
    # -------------------
    # Filter logic
    # -------------------
    if selected_countries:
        dff = df[df[country_col].isin(selected_countries)]
        summary = f"Selected: {', '.join(selected_countries[:8])}"
    else:
        dff = df
        summary = "Viewing: Global (all countries)"

    # -------------------
    # Cards
    # -------------------
    total_pop = f"{int(dff[pop_col].sum()):,}" if not dff.empty else "0"
    largest = dff.loc[dff[pop_col].idxmax()][country_col] if not dff.empty else "N/A"
    largest_pop = int(dff[pop_col].max()) if not dff.empty else 0
    avg_density = round(dff[density_col].mean(), 2) if not dff.empty else 0
    median_age = round(dff[median_age_col].median(), 1) if not dff.empty else 0
    avg_urban = round(dff[urban_col].mean(), 1) if not dff.empty else 0

    cards = [
        dbc.Col(metric_card("Total Population", total_pop, "Sum of selection"), md=3),
        dbc.Col(metric_card("Largest Country", f"{largest} — {largest_pop:,}", "by population"), md=3),
        dbc.Col(metric_card("Avg Density", f"{avg_density}", "people/km²"), md=2),
        dbc.Col(metric_card("Median Age", f"{median_age}", "years"), md=2),
        dbc.Col(metric_card("Urban Population", f"{avg_urban}%", "average %"), md=2),
    ]

    # -------------------
    # Map
    # -------------------
    map_fig = px.choropleth(
        dff,  # ✅ use filtered data
        locations=country_col,
        locationmode="country names",
        color=pop_col,
        hover_name=country_col,
        color_continuous_scale="Reds",
        title="🗺️ World Population (2025)"
    )
    map_fig.update_geos(showcoastlines=True, projection_type="natural earth")
    map_fig.update_layout(margin=dict(l=0, r=0, t=40, b=0))

    # -------------------
    # Bar Chart
    # -------------------
    top_df = dff.nlargest(15, pop_col)
    bar_fig = px.bar(
        top_df, x=country_col, y=pop_col, color=pop_col,
        title="🏙️ Top 15 Most Populous (Selection)",
        text_auto=".2s"
    )
    bar_fig.update_layout(xaxis_tickangle=-45, paper_bgcolor="rgba(0,0,0,0)")

    # -------------------
    # Scatter
    # -------------------
    scatter_fig = px.scatter(
        dff, x=density_col, y=fert_col, size=pop_col, color=median_age_col,
        hover_name=country_col, color_continuous_scale="Plasma",
        title="👶 Fertility vs Density (Filtered)"
    )
    scatter_fig.update_xaxes(type="log", title="Density (log scale)")
    scatter_fig.update_yaxes(title="Fertility Rate")

    # -------------------
    # Median Age Chart
    # -------------------
    median_df = dff.nlargest(20, median_age_col)
    median_fig = px.bar(
        median_df, x=country_col, y=median_age_col, color=median_age_col,
        color_continuous_scale="plasma",
        title="📊 Highest Median Age (Selection)"
    )
    median_fig.update_layout(
        xaxis_tickangle=-45,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(t=50, b=100)
    )

    return summary, cards, map_fig, bar_fig, scatter_fig, median_fig













# -------------------
# Run
# -------------------
if __name__ == "__main__":
    app.run(debug=True)
