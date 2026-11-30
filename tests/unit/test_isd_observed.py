"""Cloud cover, ceiling, visibility and rain from ISD reports (providers/isd_observed.py): only what a
station reported, with NOAA's codes, and nothing carried between fields."""

import io
import json

import httpx
import numpy as np
import pandas as pd
import pytest
from test_data_gaps import _discovery, _manifest

from openepw.config import RuntimeConfig
from openepw.epw import read_epw
from openepw.models import FetchTask, WeatherRequest
from openepw.providers import isd_observed
from openepw.providers.http import HttpClient
from openepw.providers.noaa_isd import NOAAProvider
from openepw.service import WeatherService, fetch_task_key

HOURS = pd.date_range("2024-01-01T01:00Z", periods=3, freq="h")


def _row(time, kind="FM-15", **fields):
    return {"DATE": f"2024-01-01T{time}:00", "REPORT_TYPE": kind, **fields}


def _observed(*rows, hours=HOURS):
    return isd_observed.observed(list(rows), hours)


def test_visibility_and_ceiling_units_codes_and_quality_flags():
    frame, _ = _observed(
        _row("01:00", VIS="016093,5,N,5", CIG="22000,5,9,N"),
        _row("02:00", VIS="000805,6,N,5", CIG="00488,1,C,N"),          # suspect visibility
        _row("03:00", VIS="999999,9,9,9", CIG="99999,9,9,N"))          # missing
    assert frame.visibility.iloc[0] == 16.093 and frame.visibility.iloc[1:].isna().all()
    assert frame.ceiling_height.iloc[0] == 77777 and frame.ceiling_height.iloc[1] == 488
    assert np.isnan(frame.ceiling_height.iloc[2])


@pytest.mark.parametrize(("fields", "total", "opaque", "route"), [
    ({"GF1": "07,04,1,99,9,99,9,00450,1,99,9,99,9"}, 9, 5, "total"),
    ({"GF1": "02,99,5,99,9,99,9,00450,1,99,9,99,9"}, 3, None, "total"),     # opaque never copied from total
    ({"GF1": "02,08,1,99,9"}, 3, None, "total"),                           # opaque above total: contradictory
    ({"GF1": "99,99,9,02,1", "GA1": "02,1,+00305,1,99,9", "GA2": "07,1,+04572,1,99,9"}, 9, None, "layers"),
    ({"GA1": "00,5,+99999,9,99,9"}, 0, None, "layers"),                    # reported clear
    ({"GF1": "07,99,3,99,9", "GA1": "04,3,+00305,1,99,9"}, None, None, None),   # erroneous flags
    ({"GF1": "09,99,1,99,9", "GA1": "08,1,+00061,1,99,9"}, None, None, None),   # obscured: no amount
    ({"GF1": "12,12,1,99,9"}, None, None, None),                            # "scattered" gives no amount
    ({}, None, None, None),
])
def test_sky_cover_codes(fields, total, opaque, route):
    frame, routes = _observed(_row("01:00", VIS="010000,1,N,1", **fields))
    if total is None:
        assert "total_sky_cover" not in frame
    else:
        assert frame.total_sky_cover.iloc[0] == total
    if opaque is None:
        assert "opaque_sky_cover" not in frame
    else:
        assert frame.opaque_sky_cover.iloc[0] == opaque
    assert routes == {name: int(name == route) for name in ("total", "layers")}


def test_rain_is_the_routine_hourly_total_never_a_running_or_longer_one():
    frame, _ = _observed(
        _row("00:51", AA1="01,0008,9,5", AA2="03,0018,9,1"),
        _row("01:33", "FM-16", AA1="01,0088,3,1"), _row("01:48", "FM-16", AA1="01,0129,9,1"),    # running totals
        _row("01:51", AA1="01,0135,9,5"),
        _row("02:00", "FM-12", AA1="06,0330,9,1"), _row("02:51", AA1="01,0000,2,5"))            # 6 h; a trace
    assert frame.liquid_precipitation.tolist() == [0.8, 13.5, 0.0]
    assert frame.liquid_precipitation_quantity.tolist() == [1.0, 1.0, 1.0]


@pytest.mark.parametrize("group", ["06,0050,9,1", "01,9999,9,9", "01,0050,9,3", "01,0050,1,1", "01,0050,3,1"])
def test_unusable_rain_stays_missing_and_is_never_zero(group):
    frame, _ = _observed(_row("01:00", AA1=group, VIS="010000,1,N,1"))
    assert list(frame) == ["visibility"]


def test_each_field_takes_its_nearest_usable_report_within_30_minutes():
    frame, _ = _observed(
        _row("00:53", VIS="005000,1,N,1", CIG="00500,1,M,N"),
        _row("01:00", "FM-12", VIS="006000,1,N,1", CIG="99999,9,9,N"),        # nearer, but no ceiling
        _row("01:30", VIS="007000,1,N,1"), _row("02:30", VIS="008000,1,N,1"),   # both 30 min from 02:00
        _row("04:00", VIS="009000,1,N,1"))                                      # too far from 03:00
    assert frame.visibility.tolist() == [6.0, 7.0, 8.0]
    assert frame.ceiling_height.iloc[0] == 500 and frame.ceiling_height.iloc[1:].isna().all()


ROWS = [{**_row("00:00", TMP="+0250,1", DEW="+0200,1", WND="180,1,N,0020,1", VIS="010000,1,N,1",
                CIG="22000,1,9,N", GA1="07,1,+01000,1,99,9", AA1="01,0012,9,1"),
         "DATE": f"2024-01-01T{hour:02d}:00:00"} for hour in range(1, 24)]
ROWS += [{**ROWS[0], "DATE": "2024-01-02T00:00:00", "VIS": "999999,9,9,9"}]


def _run(tmp_path):
    asked = []

    def answer(request):
        asked.append(request.url.params["dataTypes"])
        return httpx.Response(200, json=ROWS)

    config = RuntimeConfig(data_root=tmp_path)
    service = WeatherService(config, http=HttpClient(config, transport=httpx.MockTransport(answer)),
                             providers=[NOAAProvider()])
    location, discovery = _discovery()
    request = WeatherRequest(locations=location, start="2024-01-01", end="2024-01-01", providers=["noaa"])
    return service, service.plan(request, discovery=discovery), asked


def test_a_new_plan_reads_records_and_writes_the_fields(tmp_path):
    service, plan, asked = _run(tmp_path)
    assert plan.tasks[0].parameters["observed"] == ["sky", "visibility", "ceiling", "precipitation"]
    bundle = service.execute(plan)
    assert {"VIS", "CIG", "GF1", "GA6", "AA4"} <= set(asked[0].split(","))
    output = _manifest(tmp_path, bundle)["outputs"][0]
    assert output["metadata"]["observed_hours"]["visibility"] == 23
    assert "24 h largest layer amount" in output["lineage"]["total_sky_cover"]["transforms"][-1]
    assert "23 of 24 h reported" in output["lineage"]["visibility"]["transforms"][-1]
    assert "opaque_sky_cover" not in output["lineage"]
    _, path = service.artifacts.resolve(bundle.weather[0].id)
    epw = read_epw(io.BytesIO(path.read_bytes()).getvalue()).data
    assert epw.total_sky_cover.iloc[0] == 9 and epw.visibility.iloc[0] == 10 and np.isnan(epw.visibility.iloc[-1])
    assert epw.ceiling_height.iloc[0] == 77777 and epw.liquid_precipitation.iloc[0] == 1.2
    assert epw.liquid_precipitation_quantity.iloc[0] == 1
    assert epw.opaque_sky_cover.isna().all()


def test_a_plan_made_before_this_still_fetches_what_it_recorded(tmp_path):
    service, plan, asked = _run(tmp_path)
    new = plan.tasks[0]
    parameters = {key: value for key, value in new.parameters.items() if key != "observed"}
    key = fetch_task_key(new.source, parameters)
    assert key != new.cache_key                       # cached retrievals are not mixed up
    old = FetchTask(id=key[:20], source=new.source, parameters=parameters, cache_key=key)
    result = NOAAProvider().fetch(old, service.http)
    assert asked[-1] == "TMP,DEW,WND"
    assert "visibility" not in result.dataset.data and "observed_hours" not in result.dataset.metadata
    assert json.loads(result.raw)
