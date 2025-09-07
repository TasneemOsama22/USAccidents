import dash
import pandas as pd
import dash_bootstrap_components as dbc
from dash import html, dcc, Input, Output
import plotly.express as px
import plotly.graph_objects as go
import holidays
import numpy as np

GLOBAL_CONTINUOUS_SCALE = "Blues"
GLOBAL_DISCRETE_SEQUENCE = px.colors.qualitative.Set1

def loadAndProcessTheData():
    df = pd.read_csv("C:\\Users\\Dell\\Downloads\\subset.csv")
    # Ensure the datetime is correct 
    df['Start_Time'] = pd.to_datetime(df['Start_Time'], errors='coerce')
    df['End_Time'] = pd.to_datetime(df['End_Time'], errors='coerce')
    df['Weather_Timestamp'] = pd.to_datetime(df['Weather_Timestamp'], errors='coerce')

    # Some more feature eng
    df['Year'] = df['Start_Time'].dt.year
    df['Month'] = df['Start_Time'].dt.month
    df['DayOfWeek'] = df['Start_Time'].dt.day_name()
    df['Hour'] = df['Start_Time'].dt.hour
    df['Part_of_Day'] = pd.cut(df['Hour'],
                            bins=[-1, 5, 11, 17, 21, 24],
                            labels=['Night', 'Morning', 'Afternoon', 'Evening', 'Night'],
                            ordered=False)
    df['MonthStart'] = df['Start_Time'].dt.to_period('M').dt.to_timestamp()

    # Holiday flag (US holidays)
    us_holidays = holidays.US(years=df['Year'].unique())
    df['Is_Holiday'] = df['Start_Time'].dt.date.astype('datetime64[ns]').isin(us_holidays)

    ## Weather categories
    weather_lower = df.get('Weather_Condition').astype(str).str.lower()

    snow_terms = [
        'snow', 'sleet', 'blizzard', 'wintry mix', 'hail', 'ice',
        'freezing rain', 'freezing drizzle'
    ]
    rain_terms = [
        'rain', 'drizzle', 'shower', 't-storm', 'thunder'
    ]
    fog_terms = [
        'fog', 'mist', 'haze', 'smoke', 'dust'
    ]

    df['Is_Snow'] = weather_lower.apply(lambda x: any(term in x for term in snow_terms))
    df['Is_Rain'] = weather_lower.apply(lambda x: any(term in x for term in rain_terms))
    df['Is_Fog']  = weather_lower.apply(lambda x: any(term in x for term in fog_terms))

    return df

df = loadAndProcessTheData()
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])

# ---------------- Global Filters ----------------
global_filters = dbc.Row([
    dbc.Col([
        html.Label("State"),
        dcc.Dropdown(
            id="state-filter",
            options=[{"label": s, "value": s} for s in sorted(df["State"].unique())],
            multi=True,
            placeholder="Select State(s)"
        )
    ], width=4),

    dbc.Col([
        html.Label("Weather Condition"),
        dcc.Dropdown(
            id="weather-filter",
            options=[{"label": w, "value": w} for w in sorted(df["Weather_Condition"].dropna().unique())],
            multi=True,
            placeholder="Select Weather Condition(s)"
        )
    ], width=4)
], className="mb-4")

# ---------------- KPI Cards ----------------
overview_kpis = dbc.Row([
    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Total Accidents", className="card-title"),
            html.H2(id="total-accidents", className="card-text")
        ])
    ]), width=4),
    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Average Severity", className="card-title"),
            html.H2(id="avg-severity", className="card-text")
        ])
    ]), width=4),
    dbc.Col(dbc.Card([
        dbc.CardBody([
            html.H5("Average Duration (hrs)", className="card-title"),
            html.H2(id="avg-duration", className="card-text")
        ])
    ]), width=4)
], className="mb-5")

# ---------------- Layout ----------------
app.layout = dbc.Container([
    dbc.Row([
        dbc.Col(html.H1("US Accidents Dashboard"), className="text-center mb-4")
    ]),
    global_filters,
    dbc.Tabs([
        # ---------------- Overview ----------------
        dbc.Tab(label="Overview", children=[
            html.Br(),
            overview_kpis,
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Accidents Over Time", className="card-title"),
                        dcc.Graph(id="accidents-over-time")
                    ])
                ]), width=12)
            ]),
        ]),

        # ---------------- Time Trends ----------------
        dbc.Tab(label="Time Trends", children=[
            html.Br(),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Accidents by Part of Day", className="card-title"),
                        dcc.Graph(id="part-of-day-bar")
                    ])
                ]), width=6),
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Accidents by Day of Week", className="card-title"),
                        dcc.Graph(id="day-of-week-bar")
                    ])
                ]), width=6),
            ]),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Monthly Accident Trends", className="card-title"),
                        dcc.Graph(id="monthly-trends")
                    ])
                ]), width=12),
            ])
        ]),

        # ---------------- Location Analysis ----------------
        dbc.Tab(label="Location Analysis", children=[
            html.Br(),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Top Accident-Prone States", className="card-title"),
                        dcc.Graph(id="state-bar")
                    ])
                ]), width=6),
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Top Cities by Accidents", className="card-title"),
                        dcc.Graph(id="city-bar")
                    ])
                ]), width=6),
            ]),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Severity by State", className="card-title"),
                        dcc.Graph(id="state-severity-map")
                    ])
                ]), width=12)
            ])
        ]),

        # ---------------- Weather Influence ----------------
        dbc.Tab(label="Weather Influence", children=[
            html.Br(),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Weather Type vs Accident Count", className="card-title"),
                        dcc.Graph(id="weather-condition-bar")
                    ])
                ]), width=6),
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Temperature vs Accidents", className="card-title"),
                        dcc.Graph(id="temperature-scatter")
                    ])
                ]), width=6),
            ]),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Visibility vs Accidents", className="card-title"),
                        dcc.Graph(id="visibility-line")
                    ])
                ]), width=12)
            ])
        ]),

        # ---------------- Severity & Danger ----------------
        dbc.Tab(label="Severity & Danger", children=[
            html.Br(),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Severity Distribution", className="card-title"),
                        dcc.Graph(id="severity-bar")
                    ])
                ]), width=6),
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Duration vs Severity", className="card-title"),
                        dcc.Graph(id="duration-severity-box")
                    ])
                ]), width=6)
            ], className='mb-5')
        ]),

        # ---------------- Holidays & Special Days ----------------
        dbc.Tab(label="Holidays & Special Days", children=[
            html.Br(),
            dbc.Row([
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Holiday vs Non-Holiday Accidents", className="card-title"),
                        dcc.Graph(id="holiday-bar")
                    ])
                ]), width=6),
                dbc.Col(dbc.Card([
                    dbc.CardBody([
                        html.H4("Holiday Trends Over Years", className="card-title"),
                        dcc.Graph(id="holiday-trend-line")
                    ])
                ]), width=6),
            ])
        ]),
        # ---------------- Prediction ----------------

        dbc.Tab(label="Prediction", children=[
    html.Br(),
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.H4("Next Year Accident Forecast", className="card-title"),
                dcc.Graph(id="prediction-graph")
            ])
        ]), width=12)
    ])
]),

    ])
], fluid=True)

def filter_data(state_vals, weather_vals):
    filtered_df = df.copy()
    if state_vals:
        filtered_df = filtered_df[filtered_df["State"].isin(state_vals)]
    if weather_vals:
        filtered_df = filtered_df[filtered_df["Weather_Condition"].isin(weather_vals)]
    return filtered_df

@app.callback(
    Output("total-accidents", "children"),
    Output("avg-severity", "children"),
    Output("avg-duration", "children"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_kpis(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals)
    
    total_accidents = len(filtered_df)
    avg_severity = round(filtered_df["Severity"].mean(), 2) if len(filtered_df) > 0 else 0
    avg_duration = round(filtered_df["Duration(h)"].mean(), 2) if len(filtered_df) > 0 else 0
    
    
    return f"{total_accidents:,}", avg_severity, avg_duration

@app.callback(
    Output("accidents-over-time", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_accidents_over_time(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    # Monthly aggregation for cleaner visualization
    monthly_counts = filtered_df.groupby([filtered_df['Start_Time'].dt.to_period('M'), 'Source']).size().reset_index(name='count')
    monthly_counts['Start_Time'] = monthly_counts['Start_Time'].dt.to_timestamp()
    
    fig = px.line(monthly_counts, x='Start_Time', y='count', color='Source', 
                  title='Monthly Accidents Over Time by Source',
                  labels={'count': 'Number of Accidents', 'Start_Time': 'Date'})
    
    fig.update_layout(hovermode='x unified', showlegend=True)
    fig.update_traces(line=dict(width=3))
    
    return fig

@app.callback(
    Output("part-of-day-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_partOfDayGraph(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    part_of_day_counts = filtered_df.groupby("Part_of_Day").size().reset_index(name="Count")
    
    # Order by logical time sequence
    order = ['Morning', 'Afternoon', 'Evening', 'Night']
    part_of_day_counts['Part_of_Day'] = pd.Categorical(part_of_day_counts['Part_of_Day'], 
                                                      categories=order, ordered=True)
    part_of_day_counts = part_of_day_counts.sort_values('Part_of_Day')
    
    fig = px.bar(part_of_day_counts, x="Part_of_Day", y="Count", 
                title="Accidents by Part of Day",
                color="Count", color_continuous_scale=GLOBAL_CONTINUOUS_SCALE)
    fig.update_layout(showlegend=False)
    
    return fig

@app.callback(
    Output("day-of-week-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_dayOfWeekGraph(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    day_counts = filtered_df.groupby("DayOfWeek").size().reset_index(name="Count")
    
    # Order by week days
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    day_counts['DayOfWeek'] = pd.Categorical(day_counts['DayOfWeek'], categories=day_order, ordered=True)
    day_counts = day_counts.sort_values('DayOfWeek')
    
    fig = px.bar(day_counts, x="DayOfWeek", y="Count",
                title="Accidents by Day of Week",
                color="Count", color_continuous_scale=GLOBAL_CONTINUOUS_SCALE)
    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickangle=45)
    
    return fig

@app.callback(
    Output("monthly-trends", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_monthlyTrends(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    # Group by actual month names for better readability
    monthly_data = filtered_df.groupby(filtered_df["Start_Time"].dt.month).size().reset_index(name="Count")
    month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                   'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    monthly_data['Month_Name'] = monthly_data['Start_Time'].map(lambda x: month_names[x-1])
    
    fig = px.line(monthly_data, x="Month_Name", y="Count", 
                 title="Seasonal Accident Patterns (Average by Month)",
                 markers=True)
    fig.update_traces(line=dict(width=4), marker=dict(size=8))
    fig.update_layout(xaxis_title="Month")
    
    return fig

@app.callback(
    Output("state-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_stateBar(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    top_states = filtered_df["State"].value_counts().nlargest(10).reset_index()
    top_states.columns = ['State', 'Count']
    
    fig = px.bar(top_states, x="State", y="Count",
                title="Top 10 States by Accident Count",
                color="Count", color_continuous_scale=GLOBAL_CONTINUOUS_SCALE)
    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickangle=45)
    
    return fig

@app.callback(
    Output("city-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_cityBar(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    top_cities = filtered_df["City"].value_counts().nlargest(10).reset_index()
    top_cities.columns = ['City', 'Count']
    
    fig = px.bar(top_cities, x="City", y="Count",
                title="Top 10 Cities by Accident Count",
                color="Count", color_continuous_scale=GLOBAL_CONTINUOUS_SCALE)
    fig.update_layout(showlegend=False)
    fig.update_xaxes(tickangle=45)
    
    return fig

@app.callback(
    Output("state-severity-map", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_SeverityHeatmap(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    state_severity = filtered_df.groupby("State")["Severity"].mean().reset_index()
    
    fig = px.choropleth(state_severity,
                       locations="State", locationmode="USA-states", 
                       color="Severity", scope="usa",
                       title="Average Accident Severity by State",
                       color_continuous_scale="RdYlBu_r")
    
    return fig

@app.callback(
    Output("weather-condition-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_weatherConditionBar(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    top_weather = filtered_df["Weather_Condition"].value_counts().nlargest(15).reset_index()
    top_weather.columns = ['Weather_Condition', 'Count']
    
    fig = px.bar(top_weather, y="Weather_Condition", x="Count", 
                orientation='h',
                title="Top 15 Weather Conditions During Accidents",
                color="Count", color_continuous_scale=GLOBAL_CONTINUOUS_SCALE)
    fig.update_layout(showlegend=False, height=600)
    
    return fig

@app.callback(
    Output("temperature-scatter", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_tempScatter(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    # Sample data for better performance if dataset is large
    if len(filtered_df) > 10000:
        sample_df = filtered_df.sample(n=10000, random_state=42)
    else:
        sample_df = filtered_df
    
    fig = px.scatter(sample_df, x="Temperature(F)", y="Severity", 
                    title="Temperature vs Severity",
                    color="Severity", size="Duration(h)",
                    hover_data=["Weather_Condition"], color_discrete_sequence=GLOBAL_DISCRETE_SEQUENCE)
    
    return fig

@app.callback(
    Output("visibility-line", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_visibilityLine(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    # Bin visibility for better visualization
    filtered_df_copy = filtered_df.copy()
    filtered_df_copy['Visibility_Binned'] = pd.cut(filtered_df_copy["Visibility(mi)"], 
                                                  bins=20, precision=1)
    
    visibility_counts = filtered_df_copy.groupby('Visibility_Binned').size().reset_index(name='Count')
    visibility_counts['Visibility_Mid'] = visibility_counts['Visibility_Binned'].apply(lambda x: x.mid)
    
    fig = px.line(visibility_counts, x="Visibility_Mid", y="Count", 
                 title="Accidents by Visibility Range",
                 markers=True)
    fig.update_xaxes(title="Visibility (miles)")
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    
    return fig

@app.callback(
    Output("severity-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_severityBar(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    severity_counts = filtered_df["Severity"].value_counts().sort_index().reset_index()
    severity_counts.columns = ['Severity', 'Count']
    
    fig = px.bar(severity_counts, x="Severity", y="Count", 
                title="Accident Severity Distribution",
                color="Severity", color_continuous_scale=GLOBAL_CONTINUOUS_SCALE)
    fig.update_layout(showlegend=False)
    
    return fig

@app.callback(
    Output("duration-severity-box", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_durationBox(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    fig = px.box(filtered_df, x="Severity", y="Duration(h)", 
                title="Duration Distribution by Severity",
                color="Severity")
    fig.update_layout(showlegend=False)
    
    return fig

@app.callback(
    Output("holiday-bar", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_holiBar(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    holiday_counts = filtered_df.groupby("Is_Holiday").size().reset_index(name="Count")
    holiday_counts['Holiday_Status'] = holiday_counts['Is_Holiday'].map({True: 'Holiday', False: 'Non-Holiday'})
    
    fig = px.bar(holiday_counts, x="Holiday_Status", y="Count", 
                title="Holiday vs Non-Holiday Accidents",
                color="Holiday_Status", color_discrete_map={'Holiday': 'red', 'Non-Holiday': 'blue'})
    fig.update_layout(showlegend=False)
    
    return fig

@app.callback(
    Output("holiday-trend-line", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
# ---------------- Prediction Callback ----------------
@app.callback(
    Output("prediction-graph", "figure"),
    Input("state-filter", "value"),
    Input("weather-filter", "value")
)
def update_prediction_graph(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals)

    # Count accidents per day
    daily_counts = filtered_df.groupby(filtered_df['Start_Time'].dt.date).size().reset_index(name='accident_count')
    daily_counts['Start_Time'] = pd.to_datetime(daily_counts['Start_Time'])
    daily_counts['day_num'] = range(len(daily_counts))

    # Linear trend fit
    slope, intercept = np.polyfit(daily_counts['day_num'], daily_counts['accident_count'], 1)

    # Monthly effect
    month_effect = filtered_df.groupby(filtered_df['Start_Time'].dt.month).size() / len(filtered_df)
    month_effect = month_effect / month_effect.mean() - 1

    # Day of week effect
    dow_effect = filtered_df.groupby(filtered_df['Start_Time'].dt.dayofweek).size() / len(filtered_df)
    dow_effect = dow_effect / dow_effect.mean() - 1

    # Severity effect
    severity_effect = filtered_df.groupby("Severity").size() / len(filtered_df)
    severity_effect = severity_effect / severity_effect.mean() - 1

    # Future prediction for next year
    future_days = 365
    last_day_num = daily_counts['day_num'].iloc[-1]
    future_dates = pd.date_range(
        start=daily_counts['Start_Time'].iloc[-1] + pd.Timedelta(days=1),
        periods=future_days
    )
    future_months = future_dates.month
    future_dows = future_dates.dayofweek
    chosen_severity = 2  # can be changed to filter severity

    future_counts = (
        intercept + slope * np.arange(last_day_num + 1, last_day_num + future_days + 1)
        + month_effect.reindex(future_months).values * intercept
        + dow_effect.reindex(future_dows).values * intercept
        + severity_effect.get(chosen_severity, 0) * intercept
    )

    pred_df = pd.DataFrame({
        'Start_Time': future_dates,
        'predicted_accidents': future_counts
    })

    # Plot historical + forecast
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily_counts['Start_Time'], y=daily_counts['accident_count'],
        mode='lines', name='Historical'
    ))
    fig.add_trace(go.Scatter(
        x=pred_df['Start_Time'], y=pred_df['predicted_accidents'],
        mode='lines', name='Predicted', line=dict(dash='dash')
    ))
    fig.update_layout(
        title="Accident Forecast for Next Year",
        xaxis_title="Date",
        yaxis_title="Accident Count"
    )

    return fig

def update_holiTrendLine(state_vals, weather_vals):
    filtered_df = filter_data(state_vals, weather_vals) if (state_vals or weather_vals) else df
    
    holiday_yearly = filtered_df.groupby([filtered_df["Start_Time"].dt.year, "Is_Holiday"]).size().reset_index(name="Count")
    holiday_yearly['Holiday_Status'] = holiday_yearly['Is_Holiday'].map({True: 'Holiday', False: 'Non-Holiday'})
    
    fig = px.line(holiday_yearly, x="Start_Time", y="Count", color="Holiday_Status", 
                 title="Holiday vs Non-Holiday Trends Over Years",
                 markers=True)
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    fig.update_xaxes(title="Year")
    
    return fig

if __name__ == "__main__":
    app.run()