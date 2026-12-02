"""
Interactive astronaut space-flight frequency dashboard.

The source CSV records astronaut cohort/selection year and the number of
space flights for each astronaut.
"""

from pathlib import Path

import pandas as pd
import numpy as np
import plotly.express as px
from dash import Dash, Input, Output, dcc, html


DATA_PATH = Path(__file__).with_name("astronauts.csv")
df = pd.read_csv(DATA_PATH)

INTERNATIONAL_DATA_PATH = Path(__file__).with_name("International Astronaut Database.csv")
international_df = pd.read_csv(INTERNATIONAL_DATA_PATH)
international_df["Total Flights"] = pd.to_numeric(
    international_df["Total Flights"], errors="coerce"
)
flight_time = international_df["Total Flight Time (ddd:hh:mm)"].str.extract(
    r"^\s*(\d+):(\d{1,2}):(\d{1,2})\s*$"
)
international_df["Flight Hours"] = (
    pd.to_numeric(flight_time[0], errors="coerce") * 24
    + pd.to_numeric(flight_time[1], errors="coerce")
    + pd.to_numeric(flight_time[2], errors="coerce") / 60
)
international_df = international_df.dropna(
    subset=["Country", "Total Flights", "Flight Hours"]
).copy()

country_profiles = (
    international_df.groupby("Country", as_index=False)
    .agg(
        Astronauts=("Name", "size"),
        **{
            "Mean Flights": ("Total Flights", "mean"),
            "Mean Flight Time (days)": ("Flight Hours", lambda values: values.mean() / 24),
            "Women (%)": ("Gender", lambda values: values.eq("Woman").mean() * 100),
        },
    )
)

df["Year"] = pd.to_numeric(df["Year"], errors="coerce")
df["Space Flights"] = pd.to_numeric(df["Space Flights"], errors="coerce").fillna(0)
df = df[df["Year"].notna() & (df["Year"] >= 1950)].copy()
df["Year"] = df["Year"].astype(int)
df["Decade"] = (df["Year"] // 10 * 10).astype(str) + "s"

status_options = [{"label": "All statuses", "value": "All"}]
status_options += [
    {"label": status, "value": status}
    for status in sorted(df["Status"].dropna().unique())
]

gender_options = [{"label": "All genders", "value": "All"}]
gender_options += [
    {"label": gender, "value": gender}
    for gender in sorted(df["Gender"].dropna().unique())
]

FLAG_CODES = {
    "Afghanistan": "af",
    "Austria": "at",
    "Belgium": "be",
    "Brazil": "br",
    "Bulgaria": "bg",
    "Canada": "ca",
    "China": "cn",
    "Cuba": "cu",
    "Czechoslovakia": "cs",
    "Denmark": "dk",
    "East Germany": "dd",
    "France": "fr",
    "Germany": "de",
    "Hungary": "hu",
    "India": "in",
    "Iran": "ir",
    "Israel": "il",
    "Italy": "it",
    "Japan": "jp",
    "Kazakhstan": "kz",
    "Malaysia": "my",
    "Mexico": "mx",
    "Mongolia": "mn",
    "Netherlands": "nl",
    "Peru": "pe",
    "Poland": "pl",
    "Romania": "ro",
    "Russia": "ru",
    "Saudi Arabia": "sa",
    "Slovakia": "sk",
    "South Africa": "za",
    "South Korea": "kr",
    "Soviet Union": "su",
    "Spain": "es",
    "Sweden": "se",
    "Switzerland": "ch",
    "Syria": "sy",
    "Ukraine": "ua",
    "United Arab Emirates": "ae",
    "United Kingdom": "gb",
    "United States": "us",
    "Vietnam": "vn",
}

missing_flags = set(country_profiles["Country"]) - set(FLAG_CODES)
if missing_flags:
    raise ValueError(f"Missing flag mappings for countries: {sorted(missing_flags)}")

max_astronauts = country_profiles["Astronauts"].max()
flag_sizes = 16 + 42 * np.sqrt(country_profiles["Astronauts"] / max_astronauts)
country_profiles["Flag Diameter"] = flag_sizes

bubble_fig = px.scatter(
    country_profiles,
    x="Mean Flight Time (days)",
    y="Mean Flights",
    size="Astronauts",
    hover_name="Country",
    custom_data=[
        "Mean Flight Time (days)",
        "Mean Flights",
        "Astronauts",
        "Women (%)",
    ],
    title="Country Spaceflight Profiles",
)
bubble_fig.update_traces(
    opacity=0.01,
    marker={"line": {"color": "white", "width": 1}, "sizemode": "diameter"},
    hovertemplate=(
        "<b>%{hovertext}</b><br>"
        "Average flight time: %{customdata[0]:.1f} days<br>"
        "Average flights per astronaut: %{customdata[1]:.2f}<br>"
        "Astronauts: %{customdata[2]}<br>"
        "Women: %{customdata[3]:.1f}%<extra></extra>"
    ),
)
plot_width = 800
plot_height = 700
plot_margins = {"l": 75, "r": 30, "t": 70, "b": 65}
x_min = 0
x_max = float(country_profiles["Mean Flight Time (days)"].max()) * 1.08
y_min = 0
y_max = max(2.0, float(country_profiles["Mean Flights"].max()) * 1.15)
x_span = x_max - x_min
y_span = y_max - y_min
plot_area_width = plot_width - plot_margins["l"] - plot_margins["r"]
plot_area_height = plot_height - plot_margins["t"] - plot_margins["b"]

country_profiles["Plot X"] = country_profiles["Mean Flight Time (days)"]
country_profiles["Plot Y"] = country_profiles["Mean Flights"]
for _, cluster in country_profiles.groupby(["Mean Flight Time (days)", "Mean Flights"]):
    if len(cluster) < 2:
        continue
    for position, row_index in enumerate(cluster.index):
        angle = 2 * np.pi * position / len(cluster)
        country_profiles.loc[row_index, "Plot X"] += (
            14 * np.cos(angle) * x_span / plot_area_width
        )
        country_profiles.loc[row_index, "Plot Y"] += (
            14 * np.sin(angle) * y_span / plot_area_height
        )

bubble_fig.data[0].x = country_profiles["Plot X"]
bubble_fig.data[0].y = country_profiles["Plot Y"]

bubble_images = []
for _, row in country_profiles.iterrows():
    diameter = float(row["Flag Diameter"])
    flag_code = FLAG_CODES[row["Country"]]
    bubble_images.append({
        "source": f"/assets/flags/circular/{flag_code}.svg",
        "x": row["Plot X"],
        "y": row["Plot Y"],
        "xref": "x",
        "yref": "y",
        "xanchor": "center",
        "yanchor": "middle",
        "sizex": diameter * x_span / plot_area_width,
        "sizey": diameter * y_span / plot_area_height,
        "sizing": "contain",
        "layer": "above",
    })

bubble_fig.update_layout(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font={"family": "Inter, Segoe UI, sans-serif", "color": "#d9e8f3"},
    title={"font": {"size": 18, "color": "#f2f7fc"}},
    xaxis_title="Average cumulative flight time (days)",
    yaxis_title="Average flights per astronaut",
    xaxis={"range": [x_min, x_max]},
    yaxis={"range": [y_min, y_max]},
    width=plot_width,
    height=plot_height,
    margin=plot_margins,
    images=bubble_images,
)
bubble_fig.update_xaxes(gridcolor="#1c2a3c", zeroline=False, linecolor="#31455d")
bubble_fig.update_yaxes(gridcolor="#1c2a3c", zeroline=False, linecolor="#31455d")

app = Dash(__name__)

app.layout = html.Div(
    className="space-dashboard",
    children=[
        html.Header(
            className="mission-hero",
            children=[
                html.Div(
                    className="hero-text",
                    children=[
                        html.Div(
                            className="mission-label",
                            children=[html.Span(className="signal-dot"), "MISSION CONTROL  /  ASTRONAUT DATA"],
                        ),
                        html.H1(["Human spaceflight ", html.Span("at a glance", className="hero-accent")]),
                        html.P(
                            "Explore astronaut selection history, flight activity, and international crew profiles."
                        ),
                    ],
                ),
                html.Div(
                    className="hero-orbit",
                    **{"aria-hidden": "true"},
                    children=[
                        html.Div(className="orbit-ring orbit-ring-one"),
                        html.Div(className="orbit-ring orbit-ring-two"),
                        html.Div(className="hero-planet"),
                        html.Div(className="hero-moon"),
                    ],
                ),
            ],
        ),
        html.Main(
            className="dashboard-content",
            children=[
                html.Section(
                    className="dashboard-panel filter-panel",
                    children=[
                        html.Div(
                            className="panel-heading",
                            children=[
                                html.Div("01", className="panel-number"),
                                html.Div([
                                    html.H2("Mission parameters"),
                                    html.P("Choose the astronaut records to explore."),
                                ]),
                            ],
                        ),
                        html.Div(
                            className="filter-grid",
                            children=[
                                html.Div([
                                    html.Label("Crew status", className="filter-label"),
                                    dcc.Dropdown(
                                        id="status-filter",
                                        options=status_options,
                                        value="All",
                                        clearable=False,
                                        className="space-dropdown",
                                    ),
                                ], className="filter-card"),
                                html.Div([
                                    html.Label("Gender", className="filter-label"),
                                    dcc.Dropdown(
                                        id="gender-filter",
                                        options=gender_options,
                                        value="All",
                                        clearable=False,
                                        className="space-dropdown",
                                    ),
                                ], className="filter-card"),
                                html.Div([
                                    html.Label("Time scale", className="filter-label"),
                                    dcc.RadioItems(
                                        id="grouping",
                                        options=[
                                            {"label": "Decade", "value": "Decade"},
                                            {"label": "Year", "value": "Year"},
                                        ],
                                        value="Decade",
                                        inline=True,
                                        className="space-radio",
                                    ),
                                ], className="filter-card"),
                                html.Div([
                                    html.Label("Frequency measure", className="filter-label"),
                                    dcc.RadioItems(
                                        id="measure",
                                        options=[
                                            {"label": "Astronauts", "value": "Astronauts"},
                                            {"label": "Space flights", "value": "Flights"},
                                        ],
                                        value="Astronauts",
                                        inline=True,
                                        className="space-radio",
                                    ),
                                ], className="filter-card"),
                            ],
                        ),
                    ],
                ),
                html.Section(
                    className="dashboard-panel",
                    children=[
                        html.Div(
                            className="panel-heading panel-heading-inline",
                            children=[
                                html.Div("02", className="panel-number"),
                                html.Div([
                                    html.H2("Astronaut flight frequency"),
                                    html.P("Selection cohorts with a linear-trend projection to 2030."),
                                ]),
                                html.Div("HISTORICAL SERIES", className="panel-tag"),
                            ],
                        ),
                        html.Div(
                            className="stat-grid",
                            children=[
                                html.Div([
                                    html.Div("CREW RECORDS", className="stat-label"),
                                    html.Div(id="summary", className="stat-value"),
                                ], className="stat-card"),
                                html.Div([
                                    html.Div("2030 TREND OUTLOOK", className="stat-label"),
                                    html.Div(id="prediction", className="stat-value forecast-value"),
                                ], className="stat-card forecast-stat"),
                            ],
                        ),
                        dcc.Graph(
                            id="frequency-chart",
                            className="space-chart",
                            style={"marginTop": "8px"},
                        ),
                        html.P(
                            "Source: astronauts.csv. Trend line: linear regression on selected time groups.",
                            className="source-note",
                        ),
                    ],
                ),
                html.Section(
                    className="dashboard-panel",
                    children=[
                        html.Div(
                            className="panel-heading panel-heading-inline",
                            children=[
                                html.Div("03", className="panel-number"),
                                html.Div([
                                    html.H2("International crew profiles"),
                                    html.P(
                                        "Flag size represents astronaut count; hover or focus a country to isolate it."
                                    ),
                                ]),
                                html.Div("42 COUNTRIES", className="panel-tag"),
                            ],
                        ),
                        html.Div(
                            className="country-chart-layout",
                            children=[
                                dcc.Graph(
                                    id="international-bubble-chart",
                                    figure=bubble_fig,
                                    className="country-chart",
                                    config={"responsive": True},
                                ),
                                html.Aside(
                                    className="country-list-panel",
                                    children=[
                                        html.H3("Countries"),
                                        html.P("Hover or focus a name to isolate its flag."),
                                        html.Div(
                                            className="country-list",
                                            children=[
                                                html.Button(
                                                    country,
                                                    type="button",
                                                    className="country-list-item",
                                                    **{"data-country-index": str(index)},
                                                )
                                                for index, country in enumerate(country_profiles["Country"])
                                            ],
                                        ),
                                    ],
                                ),
                            ],
                        ),
                        html.P(
                            [
                                "Source: ",
                                html.A(
                                    "International Astronaut Database (1961–2021)",
                                    href="https://www.kaggle.com/datasets/kazushiadachi/international-astronaut-dataset-19612021",
                                    target="_blank",
                                ),
                                ".",
                            ],
                            className="source-note",
                        ),
                    ],
                ),
            ],
        ),
        html.Footer("ORBITAL DATA OBSERVATORY  ·  HUMAN SPACEFLIGHT RECORDS", className="dashboard-footer"),
    ],
)


@app.callback(
    Output("frequency-chart", "figure"),
    Output("summary", "children"),
    Output("prediction", "children"),
    Input("status-filter", "value"),
    Input("gender-filter", "value"),
    Input("grouping", "value"),
    Input("measure", "value"),
)
def update_chart(status, gender, grouping, measure):
    filtered = df.copy()
    if status != "All":
        filtered = filtered[filtered["Status"] == status]
    if gender != "All":
        filtered = filtered[filtered["Gender"] == gender]

    if measure == "Flights":
        frequencies = (
            filtered.groupby(grouping, as_index=False)["Space Flights"]
            .sum()
            .rename(columns={"Space Flights": "Frequency"})
        )
        y_title = "Recorded space flights"
        chart_title = "Astronaut Space-Flight Frequency"
    else:
        frequencies = (
            filtered.groupby(grouping, as_index=False)
            .size()
            .rename(columns={"size": "Frequency"})
        )
        y_title = "Number of astronauts"
        chart_title = "Astronaut Selection Frequency"

    if grouping == "Year":
        frequencies = frequencies.sort_values("Year")
    else:
        frequencies["_decade"] = frequencies["Decade"].str[:-1].astype(int)
        frequencies = frequencies.sort_values("_decade").drop(columns="_decade")

    fig = px.bar(
        frequencies,
        x=grouping,
        y="Frequency",
        title=chart_title,
        text="Frequency",
    )
    fig.update_traces(textposition="outside")

    if grouping == "Year":
        trend_x = frequencies["Year"].astype(float).to_numpy()
        trend_label = "Year"
        future_x = 2030.0
    else:
        trend_x = frequencies["Decade"].str[:-1].astype(float).to_numpy()
        trend_label = "Decade"
        future_x = 2030.0

    trend_y = frequencies["Frequency"].astype(float).to_numpy()
    if len(trend_x) >= 2:
        slope, intercept = np.polyfit(trend_x, trend_y, 1)
        fitted = slope * trend_x + intercept
        prediction = max(0.0, slope * future_x + intercept)

        residual_sum = float(((trend_y - fitted) ** 2).sum())
        total_sum = float(((trend_y - trend_y.mean()) ** 2).sum())
        r_squared = 1.0 - residual_sum / total_sum if total_sum else 0.0

        if grouping == "Year":
            fit_start = 1959
            fit_end = 2030
            fit_x = np.arange(fit_start, fit_end + 1)
            trend_x_axis = [int(x) for x in fit_x]
            prediction_x_axis = [2030]
        else:
            fit_start = int(trend_x.min())
            fit_end = 2030
            fit_x = np.arange(fit_start, fit_end + 1, 10)
            trend_x_axis = [f"{int(x)}s" for x in fit_x]
            prediction_x_axis = ["2030s"]

        fig.add_scatter(
            x=trend_x_axis,
            y=np.maximum(0, slope * fit_x + intercept),
            mode="lines",
            name="Flight trail glow",
            line={"color": "#ff9e65", "width": 9},
            opacity=0.16,
            showlegend=False,
            hoverinfo="skip",
        )
        fig.add_scatter(
            x=trend_x_axis,
            y=np.maximum(0, slope * fit_x + intercept),
            mode="lines",
            name="Best-fit flight trail",
            line={"color": "#ff9e65", "width": 3, "dash": "dash"},
            hoverinfo="skip",
        )
        fig.add_scatter(
            x=prediction_x_axis,
            y=[prediction],
            mode="text",
            text=["🚀"],
            textposition="middle center",
            textfont={
                "size": 29,
                "family": "Apple Color Emoji, Segoe UI Emoji, Noto Color Emoji",
            },
            name="2030 rocket prediction",
            hovertemplate=(
                f"2030 predicted {y_title.lower()}: {prediction:.1f}"
                "<extra></extra>"
            ),
        )
        forecast = (
            f"2030 {y_title.lower()} prediction: {prediction:.1f} "
            f"(linear trend: {slope:+.3f} per {trend_label.lower()}, R-squared {r_squared:.3f})"
        )
    else:
        forecast = "2030 prediction unavailable: fewer than two groups remain after filtering."

    fig.update_layout(
        xaxis_title="Selection decade" if grouping == "Decade" else "Selection year",
        yaxis_title=y_title,
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Inter, Segoe UI, sans-serif", "color": "#d9e8f3"},
        title={"font": {"size": 18, "color": "#f2f7fc"}},
        margin={"l": 58, "r": 30, "t": 65, "b": 55},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "right",
            "x": 1,
            "bgcolor": "rgba(0,0,0,0)",
        },
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#31455d")
    fig.update_yaxes(gridcolor="#1c2a3c", zeroline=False, linecolor="#31455d")

    flight_count = int(filtered["Space Flights"].sum())
    summary = (
        f"{len(filtered):,} matching astronauts | "
        f"{flight_count:,} recorded space flights"
    )
    return fig, summary, forecast


if __name__ == "__main__":
    app.run(debug=False)
