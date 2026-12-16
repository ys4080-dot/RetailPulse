import calendar

import plotly.express as px
from dash import Dash, Input, Output, dcc, html
from plotly import graph_objects as go

from analytics import calculate, catalog, query_sales

COLORS = ["#185B52", "#B65534", "#416D9C", "#8765A0", "#A47625"]
CHARTS = ("trend", "growth", "seasonality", "opportunity")
LEGEND_CHARTS = {"trend": "Monthly sales categories", "opportunity": "Opportunity matrix categories"}


def empty_chart(message):
    fig = go.Figure()
    fig.add_annotation(text=message, x=0.5, y=0.5, showarrow=False)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    return fig


def figures(monthly):
    data, summary, heat = calculate(monthly)
    names = {"industry": "Category", "month": "Month", "sales_b": "Sales (USD billions)",
             "growth": "Annual sales growth (%)", "uplift": "Median holiday uplift (%)"}
    year = int(summary["year"].max())
    trend = px.line(data, x="month", y="sales_b", color="industry", labels=names,
                    title="Monthly retail sales", color_discrete_sequence=COLORS)
    comparison = summary.dropna(subset=["growth"])
    growth = empty_chart("Select at least two years to calculate annual growth.")
    opportunity = empty_chart("Select at least two years to compare opportunities.")
    if not comparison.empty:
        growth = px.bar(comparison.sort_values("growth"), x="growth", y="industry", orientation="h",
                        labels=names, title=f"{year} sales growth vs. previous year",
                        color_discrete_sequence=COLORS)
        growth.update_layout(showlegend=False)
        opportunity = px.scatter(comparison, x="growth", y="uplift", size="sales_b",
                                 color="industry", hover_name="industry", labels=names,
                                 title=f"Holiday opportunity matrix · {year} growth",
                                 color_discrete_sequence=COLORS, size_max=48)
        opportunity.add_vline(x=0, line_dash="dot", line_color="#69746f")
        opportunity.add_hline(y=0, line_dash="dot", line_color="#69746f")
    heat = heat.reindex(columns=range(1, 13))
    seasonal = go.Figure(go.Heatmap(
        z=heat.to_numpy(), y=heat.index.tolist(), x=list(calendar.month_abbr)[1:],
        colorscale=[[0, "#D1DFF1"], [0.5, "#F5F4EF"], [1, "#197061"]],
        zmid=100, colorbar={"title": "Index"},
        hovertemplate="%{y}<br>%{x}: %{z:.1f}<extra></extra>",
    ))
    seasonal.update_layout(title="Typical month relative to the annual monthly average")
    return trend, growth, seasonal, opportunity


def chart_panel(chart):
    graph = dcc.Graph(id=chart, config={"displaylogo": False})
    if chart not in LEGEND_CHARTS:
        return graph
    return html.Div([
        graph,
        html.Ul(id=f"{chart}-legend", **{"aria-label": LEGEND_CHARTS[chart]},
                style={"listStyle": "none", "padding": "12px 4px 0", "margin": "0",
                       "borderTop": "1px solid #d7ded7"}),
    ])


def legend_items(figure, chart):
    figure.update_layout(showlegend=False, margin={"b": 76})
    return [
        html.Li([
            html.Span("━" if chart == "trend" else "●",
                      style={"color": trace.line.color or trace.marker.color},
                      **{"aria-hidden": "true"}),
            html.Span(trace.name),
        ], style={"display": "grid", "gridTemplateColumns": "1em minmax(0, 1fr)",
                  "gap": "6px", "marginBottom": "6px", "fontSize": "13px",
                  "lineHeight": "1.4", "overflowWrap": "anywhere"})
        for trace in figure.data
    ]


def make_app():
    industries, first, last, captured = catalog()
    codes = [code for code, _ in industries]
    app = Dash(__name__, title="RetailPulse | U.S. Holiday Sales")
    app.layout = html.Main([
        html.Header([
            html.P("U.S. RETAIL INTELLIGENCE", className="eyebrow"),
            html.H1("RetailPulse"),
            html.P("Compare retail growth and holiday-season sales across U.S. store categories."),
        ]),
        html.Section([
            html.Div([
                html.Label("Store categories", htmlFor="categories"),
                dcc.Dropdown([{"label": name, "value": code} for code, name in industries],
                             codes, multi=True, id="categories"),
            ]),
            html.Div([
                html.Label("Calendar years", htmlFor="years"),
                dcc.RangeSlider(first, last, 1, value=[first, last], id="years",
                                marks={year: str(year) for year in range(first, last + 1)}),
            ]),
        ], className="filters"),
        html.P(id="status", role="status"),
        html.Section([chart_panel(chart) for chart in CHARTS],
                     className="charts", **{"aria-label": "Retail sales charts"}),
        html.Details([
            html.Summary("Data and metric definitions"),
            html.P("Annual growth compares the latest selected calendar year with the prior "
                   "selected year. Heatmap values are the median monthly index across selected "
                   "years. An index of 100 equals the annual monthly average."),
            html.P("Holiday uplift is the median across selected years of the percentage "
                   "difference between average November–December and January–October sales. "
                   "Bubble size represents latest-year sales."),
            html.P("Sales are nominal and unadjusted for seasonality. Monthly store-category "
                   "estimates cannot isolate specific shopping days or advertising returns."),
            html.A("Source: U.S. Census Bureau Monthly Retail Trade Survey",
                   href="https://www.census.gov/retail/index.html"),
            html.P(f"Snapshot retrieved {captured[:10]} UTC."),
        ]),
    ])

    @app.callback(
        [Output("status", "children"), *[Output(chart, "figure") for chart in CHARTS],
         *[Output(f"{chart}-legend", property_name) for chart in LEGEND_CHARTS
           for property_name in ("children", "hidden")]],
        Input("categories", "value"), Input("years", "value"),
    )
    def update(selected, years):
        selected = [code for code in (selected or []) if code in codes]
        if not selected or not years:
            message = "Select at least one category and a year range."
            charts = tuple(empty_chart(message) for _ in CHARTS)
        else:
            start, end = map(int, years)
            monthly = query_sales(selected, start, end)
            if monthly.empty:
                message = "No observations match the selected filters."
                charts = tuple(empty_chart(message) for _ in CHARTS)
            else:
                message = f"{monthly['industry'].nunique()} categories · {start}–{end} · Not seasonally adjusted"
                charts = figures(monthly)
        for chart in charts:
            chart.update_layout(template="plotly_white", margin={"l": 35, "r": 30, "t": 65, "b": 40},
                                font={"family": "Arial, sans-serif", "color": "#26342f"},
                                legend={"orientation": "h", "title_text": ""})
        legends = []
        for chart, figure in zip(CHARTS, charts):
            if chart in LEGEND_CHARTS:
                items = legend_items(figure, chart)
                legends.extend((items, not items))
        return message, *charts, *legends

    return app


if __name__ == "__main__":
    make_app().run(debug=False)
