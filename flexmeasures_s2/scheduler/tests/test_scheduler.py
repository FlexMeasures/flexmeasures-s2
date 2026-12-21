from datetime import timedelta

import pandas as pd

from flexmeasures.data.models.generic_assets import GenericAsset, GenericAssetType
from flexmeasures.data.models.time_series import Sensor
from flexmeasures.data.services.scheduling import make_schedule

from flexmeasures_s2 import S2_SCHEDULER_SPECS


def test_s2_scheduler_saves_schedule_at_capacity(db):
    """Run the S2 scheduler through FlexMeasures and check the schedule it stores.

    The dummy scheduler plans to consume at maximum capacity, in every step from start (inclusive) to end (exclusive).
    """
    asset_type = GenericAssetType(name="S2 device")
    asset = GenericAsset(name="S2 test device", generic_asset_type=asset_type)
    sensor = Sensor(
        name="power",
        generic_asset=asset,
        unit="MW",
        event_resolution=timedelta(minutes=15),
    )
    # Set the capacity after creating the sensor, like the usage note in flexmeasures_s2/__init__.py does for the scheduler specs:
    # since FlexMeasures v0.29, passing capacity_in_mw to the Sensor constructor moves it to the asset's flex-model.
    sensor.attributes["capacity_in_mw"] = 2.5
    db.session.add_all([asset_type, asset, sensor])
    db.session.flush()

    start = pd.Timestamp("2025-01-01T00:00", tz="Europe/Amsterdam")
    end = pd.Timestamp("2025-01-01T04:00", tz="Europe/Amsterdam")
    make_schedule(
        asset_or_sensor={"class": "Sensor", "id": sensor.id},
        start=start,
        end=end,
        belief_time=start,
        resolution=sensor.event_resolution,
        scheduler_specs=S2_SCHEDULER_SPECS,
    )

    schedule = sensor.search_beliefs(
        event_starts_after=start, event_ends_before=end, most_recent_beliefs_only=True
    )
    assert len(schedule) == 16
    # FlexMeasures records consumption as negative values on power sensors (unless the sensor says consumption_is_positive).
    assert (schedule["event_value"] == -2.5).all()
    event_starts = schedule.index.get_level_values("event_start")
    assert event_starts[0] == start
    assert event_starts[-1] == end - sensor.event_resolution
