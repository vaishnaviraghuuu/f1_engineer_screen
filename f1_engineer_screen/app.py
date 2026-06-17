import os
import streamlit as st
import fastf1
import plotly.graph_objects as go

from analysis import *
from telemetry import *

os.makedirs("cache", exist_ok=True)
fastf1.Cache.enable_cache("cache")

st.set_page_config(
    page_title="F1 Engineer Screen",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background-color: #000000;
}

label, p, h1, h2, h3, h4, h5, h6, span {
    color: white !important;
}

[data-baseweb="select"] {
    color: white !important;
}

.stButton > button {
    background-color: #111111;
    color: white;
    border: 1px solid #444444;
}

[data-testid="stMetricValue"],
[data-testid="stMetricLabel"] {
    color: white !important;
}

</style>
""", unsafe_allow_html=True)

st.title("🏎️ F1 Engineer Screen")

year = st.selectbox(
    "Year",
    [2025, 2024]
)

with st.spinner("Loading calendar..."):
    schedule = fastf1.get_event_schedule(year)

race = st.selectbox(
    "Race",
    schedule["EventName"].tolist()
)

session_type = st.selectbox(
    "Session",
    ["Q", "R", "FP1", "FP2", "FP3"]
)

if st.button("Load Session"):

    with st.spinner("Loading session..."):

        session = load_session(
            year,
            race,
            session_type
        )

        st.session_state["session"] = session


if "session" in st.session_state:

    session = st.session_state["session"]

    driver = st.selectbox(
        "Driver",
        sorted(session.drivers)
    )

    laps = get_driver_laps(session, driver)

    if laps.empty:
        st.error("No laps found for selected driver.")
        st.stop()

    lap_numbers = laps["LapNumber"].dropna().astype(int).tolist()

    selected_lap_number = st.selectbox(
        "Lap",
        lap_numbers
    )

    lap = laps[laps["LapNumber"] == selected_lap_number].iloc[0]
    tel = get_telemetry(lap)

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Fastest Lap", str(lap["LapTime"]))

    with c2:
        st.metric("Team", lap["Team"])

    with c3:
        st.metric("Tyre", lap["Compound"])

    with c4:
        st.metric("Lap #", int(lap["LapNumber"]))

    st.divider()

    st.subheader("Sector Analysis")

    s1, s2, s3 = st.columns(3)

    with s1:
        st.metric("Sector 1", str(lap["Sector1Time"]))

    with s2:
        st.metric("Sector 2", str(lap["Sector2Time"]))

    with s3:
        st.metric("Sector 3", str(lap["Sector3Time"]))

    st.divider()

    fig_speed = go.Figure()

    fig_speed.add_trace(
        go.Scatter(
            x=tel["Distance"],
            y=tel["Speed"],
            mode="lines",
            name="Speed"
        )
    )

    fig_speed.update_layout(
        title="Speed Trace",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font_color="white",
        height=450,
        xaxis_title="Distance (m)",
        yaxis_title="Speed (km/h)"
    )

    st.plotly_chart(fig_speed, use_container_width=True)

    fig_controls = go.Figure()

    fig_controls.add_trace(
        go.Scatter(
            x=tel["Distance"],
            y=tel["Throttle"],
            mode="lines",
            name="Throttle %"
        )
    )

    if "Brake" in tel.columns:
        fig_controls.add_trace(
            go.Scatter(
                x=tel["Distance"],
                y=tel["Brake"].astype(int) * 100,
                mode="lines",
                name="Brake %"
            )
        )

    fig_controls.update_layout(
        title="Throttle / Brake",
        template="plotly_dark",
        paper_bgcolor="black",
        plot_bgcolor="black",
        font_color="white",
        height=450,
        xaxis_title="Distance (m)",
        yaxis_title="Percentage"
    )

    st.plotly_chart(fig_controls, use_container_width=True)

    if "RPM" in tel.columns:

        fig_rpm = go.Figure()

        fig_rpm.add_trace(
            go.Scatter(
                x=tel["Distance"],
                y=tel["RPM"],
                mode="lines",
                name="RPM"
            )
        )

        fig_rpm.update_layout(
            title="Engine RPM",
            template="plotly_dark",
            paper_bgcolor="black",
            plot_bgcolor="black",
            font_color="white",
            height=450,
            xaxis_title="Distance (m)",
            yaxis_title="RPM"
        )

        st.plotly_chart(fig_rpm, use_container_width=True)

    if "nGear" in tel.columns:

        fig_gear = go.Figure()

        fig_gear.add_trace(
            go.Scatter(
                x=tel["Distance"],
                y=tel["nGear"],
                mode="lines",
                name="Gear"
            )
        )

        fig_gear.update_layout(
            title="Gear Usage",
            template="plotly_dark",
            paper_bgcolor="black",
            plot_bgcolor="black",
            font_color="white",
            height=450,
            xaxis_title="Distance (m)",
            yaxis_title="Gear"
        )

        st.plotly_chart(fig_gear, use_container_width=True)

    with st.expander("Raw Telemetry Data"):
        st.dataframe(tel.head(100))