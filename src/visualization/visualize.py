import altair as alt
import pandas as pd
import requests
import streamlit as st

import sys
from pathlib import Path
# Add the project root to Python's import path
project_root = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(project_root))

from src.models.predict_model import *

st.set_page_config(page_title="Air Traffic Dashboard", page_icon="✈️", layout="wide")
st.html("<style>[data-testid='stHeaderActionElements'] {display: none;}</style>")  # hide links next to headers

@st.cache_data(ttl=300)
def get_arrdep_stats():
    # ONLY WORKS LOCALLY, CHANGE WHEN WE DOCKERIZE
    response = requests.get("http://127.0.0.1:8000/stats/")
    return response.json()["metrics"]["hourly_departures"], response.json()["metrics"]["hourly_arrivals"]

@st.cache_data(ttl=300)
def get_state_stats():
    # ONLY WORKS LOCALLY, CHANGE WHEN WE DOCKERIZE
    response = requests.get("http://127.0.0.1:8000/stats/continents/")
    return response.json()["continent_traffic"]

CONTINENT_COLUMNS = [
    "Europe",
    "North America",
    "Asia",
    "South America",
    "Africa",
    "Oceania",
]
COMPARISON_HOURS = [9, 14, 19]


def prepare_airport_data(dataframe: pd.DataFrame) -> pd.DataFrame:
    """
    Converts airport date/time strings and adds labels for chart axes.
    :param dataframe: Airport arrivals or departures dataframe.
    :results: Dataframe with parsed date/time values and hour labels.
    """
    prepared = dataframe.copy()
    # Neon stores UTC times: convert to Berlin time so hours match the collection windows
    prepared["date_time"] = pd.to_datetime(prepared["date_time"]).dt.tz_localize("UTC").dt.tz_convert("Europe/Berlin")
    prepared["hour_label"] = prepared["date_time"].dt.strftime("%H:%M")
    return prepared


def hourly_chart(dataframe: pd.DataFrame, title: str) -> alt.Chart:
    """
    Builds an hourly bar chart for a single airport dataset.
    :param dataframe: Airport dataframe for one airport.
    :param title: Chart title.
    :results: Altair hourly bar chart.
    """
    return (
        alt.Chart(dataframe)
        .mark_bar(color="#2a6fbb")
        .encode(
            x=alt.X("hour_label:N", title="Hour", sort="ascending"),
            y=alt.Y("mean(count):Q", title="Average flights per day"),
            tooltip=[
                alt.Tooltip("hour_label:N", title="Hour"),
                alt.Tooltip("mean(count):Q", title="Average flights", format=".1f"),
            ],
        )
        .properties(title=title, height=310)
    )


def airport_comparison_chart(dataframe: pd.DataFrame, title: str) -> alt.Chart:
    """
    Builds a grouped airport comparison chart for the three shared hours.
    :param dataframe: Airport arrivals or departures dataframe.
    :param title: Chart title.
    :results: Altair grouped bar chart.
    """
    comparison = dataframe[dataframe["date_time"].dt.hour.isin(COMPARISON_HOURS)]
    return (
        alt.Chart(comparison)
        .mark_bar()
        .encode(
            x=alt.X("hour_label:N", title="Hour", sort=["09:00", "14:00", "19:00"]),
            xOffset="airport:N",
            y=alt.Y("mean(count):Q", title="Average flights per day"),
            color=alt.Color("airport:N", title="Airport"),
            tooltip=[
                alt.Tooltip("airport:N", title="Airport"),
                alt.Tooltip("hour_label:N", title="Hour"),
                alt.Tooltip("mean(count):Q", title="Average flights", format=".1f"),
            ],
        )
        .properties(title=title, height=330)
    )


def continent_data(snapshot: pd.Series) -> pd.DataFrame:
    """
    Converts one wide state snapshot into continent/count rows.
    :param snapshot: One row from the states dataframe.
    :results: Dataframe containing continent names and aircraft counts.
    """
    return pd.DataFrame({"continent": CONTINENT_COLUMNS, "count": [snapshot[name] for name in CONTINENT_COLUMNS]})


def continent_pie_chart(dataframe: pd.DataFrame) -> alt.Chart:
    """
    Builds a pie chart of aircraft counts by continent.
    :param dataframe: Dataframe containing continent names and aircraft counts.
    :results: Altair pie chart.
    """
    return (
        alt.Chart(dataframe)
        .mark_arc(innerRadius=45)
        .encode(
            theta=alt.Theta("count:Q", title="Aircraft"),
            color=alt.Color("continent:N", title="Continent"),
            tooltip=[
                alt.Tooltip("continent:N", title="Continent"),
                alt.Tooltip("count:Q", title="Aircraft"),
            ],
        )
        .properties(title="Planes in the sky by continent", height=350)
    )


def continent_bar_chart(dataframe: pd.DataFrame) -> alt.Chart:
    """
    Builds a bar chart of aircraft counts by continent.
    :param dataframe: Dataframe containing continent names and aircraft counts.
    :results: Altair bar chart.
    """
    return (
        alt.Chart(dataframe.sort_values("count", ascending=False))
        .mark_bar(color="#32a852")
        .encode(
            x=alt.X("count:Q", title="Aircraft"),
            y=alt.Y("continent:N", title="Continent", sort="-x"),
            tooltip=[
                alt.Tooltip("continent:N", title="Continent"),
                alt.Tooltip("count:Q", title="Aircraft"),
            ],
        )
        .properties(title="Planes by continent", height=350)
    )

# Prepare data
departures, arrivals = get_arrdep_stats()
ARRIVALS_DF = pd.DataFrame(arrivals).rename(columns={"datetime": "date_time"})
DEPARTURES_DF = pd.DataFrame(departures).rename(columns={"datetime": "date_time"})

STATES_DF = pd.DataFrame(get_state_stats()).rename(
    columns={
        "europe": "Europe",
        "north_america": "North America",
        "asia": "Asia",
        "south_america": "South America",
        "africa": "Africa",
        "oceania": "Oceania",
    }
)
STATES_DF["date_time"] = pd.to_datetime(STATES_DF["date"] + " " + STATES_DF["hour"].astype(str).str.zfill(2) + ":00")
STATES_DF["Total Count"] = STATES_DF[CONTINENT_COLUMNS].sum(axis=1)

ARRIVALS_DF = prepare_airport_data(ARRIVALS_DF)
DEPARTURES_DF = prepare_airport_data(DEPARTURES_DF)
STATES_DF["date_time"] = pd.to_datetime(STATES_DF["date_time"])

# Title and headers
st.title("Air Traffic Dashboard")
st.caption("Sep26_bde_int_dst_airlines: Adam, Clyde, Mythili, Thao")
st.divider()
st.header("Aircraft Departures and Arrivals")
st.write("\n")

############################
######## FRA Stats #########
############################

fra_arrivals = ARRIVALS_DF[ARRIVALS_DF["airport"] == "FRA"]
fra_departures = DEPARTURES_DF[DEPARTURES_DF["airport"] == "FRA"]

hourly_arrivals_column, hourly_departures_column = st.columns(2)
with hourly_arrivals_column:
    st.altair_chart(hourly_chart(fra_arrivals, "Average hourly arrivals at FRA"), width="stretch")
with hourly_departures_column:
    st.altair_chart(hourly_chart(fra_departures, "Average hourly departures at FRA"), width="stretch")

#############################################
######## FRA/MUC/HAM/BER Comparison #########
#############################################

arrival_comparison_column, departure_comparison_column = st.columns(2)
with arrival_comparison_column:
    st.altair_chart(
        airport_comparison_chart(ARRIVALS_DF, "Average arrival comparison: FRA, MUC, HAM, BER"),
        width="stretch",
    )
with departure_comparison_column:
    st.altair_chart(
        airport_comparison_chart(DEPARTURES_DF, "Average departure comparison: FRA, MUC, HAM, BER"),
        width="stretch",
    )


###############################
######## States Stats #########
###############################

st.divider()
st.header("Aircraft Locations at a Snapshot in Time")

input_column, detail_column = st.columns([1, 1.5], vertical_alignment="center")
with input_column:
    with st.container(border=True):
        snapshot_options = STATES_DF["date_time"].dt.strftime("%Y-%m-%d %H:%M").tolist()
        snapshot_options_dates = STATES_DF["date_time"].dt.date.tolist()
        snapshot_options_time = STATES_DF["date_time"].dt.strftime("%H:%M").unique().tolist()

        date_column, time_column = st.columns(2)
        with date_column:
            selected_date = st.date_input(
                "Date",
                value=snapshot_options_dates[0],
                min_value=snapshot_options_dates[0],
                max_value=snapshot_options_dates[-1],
            ).strftime("%Y-%m-%d")
        with time_column:
            selected_time = st.selectbox("Time", snapshot_options_time)
        selected_snapshot_label = f"{selected_date} {selected_time}"
        selected_snapshot = STATES_DF.loc[snapshot_options.index(selected_snapshot_label)]
        selected_continents = continent_data(selected_snapshot)
        col_a, col_b, col_c = st.columns([1,5,1])
        with col_b:
            st.markdown(
                f"<h3 style='text-align: center;'>Total Planes: {selected_snapshot['Total Count']:,}</h3>",
                unsafe_allow_html=True,
            )
with detail_column:
    st.dataframe(
        selected_continents.rename(columns={"continent": "Continent", "count": "Aircraft count"}),
        hide_index=True,
        width="stretch",
    )

st.write("\n")
pie_column, continent_bar_column = st.columns(2)
with pie_column:
    st.altair_chart(continent_pie_chart(selected_continents), width="stretch")
with continent_bar_column:
    st.altair_chart(continent_bar_chart(selected_continents), width="stretch")


#########################################
######## Machine Learning Plots #########
#########################################
st.divider()
st.header("Machine Learning")
st.caption("Random forest model trained on hourly arrivals at FRA")
st.write("\n")

model_column, forecast_column = st.columns(2, gap="large")
with model_column:
    with st.container(border=True):
        st.subheader("Model Accuracy")
        st.caption("Actual vs. predicted hourly arrivals on the test period")
        curve_chart(results)
with forecast_column:
    with st.container(border=True):
        st.subheader("Forecast: Next 7 Days")
        st.caption("Predicted daily arrivals at FRA")
        predict_week(results)
