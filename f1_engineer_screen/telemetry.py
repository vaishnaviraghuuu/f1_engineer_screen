import fastf1


def load_session(year, race, session_type):
    session = fastf1.get_session(
        year,
        race,
        session_type
    )

    session.load()

    return session


def get_driver_laps(session, driver):
    return session.laps.pick_drivers(driver)


def get_fastest_lap(session, driver):
    laps = session.laps.pick_drivers(driver)
    return laps.pick_fastest()


def get_telemetry(lap):
    return lap.get_car_data().add_distance()


def get_event_schedule(year):
    return fastf1.get_event_schedule(year)