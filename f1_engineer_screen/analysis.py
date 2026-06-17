import numpy as np


def top_speed(tel):
    return round(tel["Speed"].max(), 2)


def avg_speed(tel):
    return round(tel["Speed"].mean(), 2)


def max_rpm(tel):
    return int(tel["RPM"].max())


def throttle_usage(tel):
    return round(tel["Throttle"].mean(), 2)


def braking_zones(tel):
    return int((tel["Brake"] > 0).sum())


def gear_usage(tel):
    return tel["nGear"].value_counts().sort_index()


def sector_times(lap):
    return {
        "Sector 1": lap["Sector1Time"],
        "Sector 2": lap["Sector2Time"],
        "Sector 3": lap["Sector3Time"]
    }


def tyre_degradation(laps):
    """
    Returns lap times for stint analysis.
    """
    laps = laps.dropna(subset=["LapTime"])

    return {
        "LapNumber": laps["LapNumber"],
        "LapTimeSeconds": laps["LapTime"].dt.total_seconds()
    }


def lap_delta(driver1_tel, driver2_tel):
    """
    Approximate speed delta between drivers.
    """
    min_len = min(len(driver1_tel), len(driver2_tel))

    delta = (
        driver1_tel["Speed"].iloc[:min_len].reset_index(drop=True)
        - driver2_tel["Speed"].iloc[:min_len].reset_index(drop=True)
    )

    return delta


def corner_analysis(tel):
    """
    Detect heavy braking points.
    """
    braking_points = tel[tel["Brake"] > 0]

    return braking_points[
        ["Distance", "Speed"]
    ]