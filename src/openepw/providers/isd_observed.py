"""Cloud cover, ceiling, visibility and rain from a station's ISD reports.

Codes follow NOAA's ISD format document (isd-format-document.pdf, read 2026-11-30) and the
EnergyPlus EPW data dictionary. Every value is one the station reported: nothing is carried
between fields or estimated from another field.

- Visibility (VIS): metres to km. Ceiling (CIG): metres; NOAA's 22000 (unlimited) is EPW 77777.
- Total sky cover: the total coverage reported (GF1), else the largest layer amount (GA1-GA6).
  A layer amount is a category (few, scattered, broken, overcast), so that route is coarser.
- Opaque sky cover: GF1 opaque coverage only, which few US stations report. It is never copied
  from total cover, because EnergyPlus works sky infrared out from it when that is missing.
- Rain: 1-hour totals (AA1-AA4) of routine reports. Special reports carry the running total
  since the last routine one, and 3, 6 and 24-hour totals cannot be split into hours, so
  neither is used. A trace is 0 mm. Hours without a 1-hour total stay missing, never 0.

Each field takes the nearest report within 30 minutes of the hour that has a usable value for it
(the earlier one when two are equally near).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

ACCEPTED_QC = ("0", "1", "4", "5")
DATA_TYPES = ("CIG", "VIS", "GF1", *(f"GA{n}" for n in range(1, 7)), *(f"AA{n}" for n in range(1, 5)))
OBSERVED = ("total_sky_cover", "opaque_sky_cover", "visibility", "ceiling_height", "liquid_precipitation")
UNLIMITED_CEILING = 77777                       # EPW's code for an unlimited ceiling
# Eighths to tenths, inside the ranges NOAA's table gives (2 eighths is 2/10-3/10, 6 is 7/10-8/10).
# Codes 09 (obscured), 10 (partial obscuration) and 11-19 (thin, dark, ...) give no amount.
TENTHS = {"00": 0, "01": 1, "02": 3, "03": 4, "04": 5, "05": 6, "06": 8, "07": 9, "08": 10}
ROUTINE_REPORTS = ("FM-12", "FM-15")            # synoptic and routine METAR; FM-16 is a special report
RAIN_CONDITIONS = ("9", "2")                    # nothing to note, or a trace
SKY_ROUTES = ("total", "layers")


def _parts(row, name):
    return [part.strip() for part in str(row.get(name) or "").split(",")]


def _number(text):
    return float(text) if text.lstrip("+-").isdigit() else np.nan


def _visibility(row):
    parts = _parts(row, "VIS")
    metres = _number(parts[0])
    if len(parts) < 2 or parts[1] not in ACCEPTED_QC or not 0 <= metres <= 160000:
        return np.nan
    return metres / 1000


def _ceiling(row):
    parts = _parts(row, "CIG")
    metres = _number(parts[0])
    if len(parts) < 2 or parts[1] not in ACCEPTED_QC or not 0 <= metres <= 22000:
        return np.nan
    return UNLIMITED_CEILING if metres == 22000 else metres


def _sky(row):
    """(total, how it was obtained, opaque) in tenths; NaN and None where not reported."""
    gf1 = _parts(row, "GF1")
    accepted = len(gf1) >= 3 and gf1[2] in ACCEPTED_QC
    total = TENTHS.get(gf1[0]) if accepted else None
    opaque = TENTHS.get(gf1[1]) if accepted else None
    if total is not None and opaque is not None and opaque > total:
        opaque = None                           # the two codes contradict each other
    route = "total" if total is not None else None
    # A report whose total is a code without an amount (obscured, thin, ...) does not say how much
    # sky the layers leave, so they do not stand in for it.
    if total is None and (not accepted or gf1[0] == "99"):
        layers = [TENTHS[parts[0]] for parts in (_parts(row, f"GA{n}") for n in range(1, 7))
                  if len(parts) >= 2 and parts[1] in ACCEPTED_QC and parts[0] in TENTHS]
        if layers:
            total, route = max(layers), "layers"
    return (np.nan if total is None else float(total), route,
            np.nan if opaque is None else float(opaque))


def _rain(row):
    """The 1-hour total (mm) of a routine report."""
    if str(row.get("REPORT_TYPE") or "").strip() not in ROUTINE_REPORTS:
        return np.nan
    for name in ("AA1", "AA2", "AA3", "AA4"):
        parts = _parts(row, name)
        if len(parts) < 4 or parts[0] != "01" or parts[3] not in ACCEPTED_QC or parts[2] not in RAIN_CONDITIONS:
            continue
        depth = _number(parts[1])
        if 0 <= depth < 9999:
            return 0.0 if parts[2] == "2" else depth / 10
    return np.nan


def _nearest(values, target):
    """Per hour, the value of the nearest report within 30 minutes that has one."""
    known = values.dropna().sort_index(kind="stable")
    known = known[~known.index.duplicated(keep="first")]
    if known.empty:
        return pd.Series(np.nan, index=target)
    # "nearest" takes the later of two equally near reports, so look at both sides instead.
    frame = pd.DataFrame({"value": known, "at": known.index})
    limit = pd.Timedelta(minutes=30)
    before = frame.reindex(target, method="ffill", tolerance=limit)
    after = frame.reindex(target, method="bfill", tolerance=limit)
    gap_before = (pd.Series(target, index=target) - before["at"]).dt.total_seconds()
    gap_after = (after["at"] - pd.Series(target, index=target)).dt.total_seconds()
    use_after = before["at"].isna() | (gap_after < gap_before)
    return after["value"].where(use_after, before["value"])


def observed(rows, target):
    """(frame, sky-cover hours per route) for the hours in ``target``; a field the station never
    reports has no column."""
    times = pd.DatetimeIndex([pd.Timestamp(row["DATE"], tz="UTC") for row in rows])
    sky = [_sky(row) for row in rows]
    columns = {
        "total_sky_cover": [total for total, _, _ in sky],
        "opaque_sky_cover": [opaque for _, _, opaque in sky],
        "visibility": [_visibility(row) for row in rows],
        "ceiling_height": [_ceiling(row) for row in rows],
        "liquid_precipitation": [_rain(row) for row in rows],
    }
    frame = pd.DataFrame(index=target)
    for name, values in columns.items():
        hourly = _nearest(pd.Series(values, index=times, dtype=float), target)
        if hourly.notna().any():
            frame[name] = hourly
    if "liquid_precipitation" in frame:         # EPW: the hours the depth accumulated over
        frame["liquid_precipitation_quantity"] = frame["liquid_precipitation"].notna().map({True: 1.0, False: np.nan})
    # The route goes through the same selection as a number, so it names the report used.
    codes = [np.nan if route is None else float(SKY_ROUTES.index(route)) for _, route, _ in sky]
    used = _nearest(pd.Series(codes, index=times, dtype=float), target)
    routes = {name: int((used == index).sum()) for index, name in enumerate(SKY_ROUTES)}
    return frame, routes


def note(name, frame, routes):
    """The lineage line for one observed field."""
    hours = int(frame[name].notna().sum())
    how = {
        "total_sky_cover": (f"{routes['total']} h total coverage (GF1), {routes['layers']} h largest layer amount "
                            "(GA1-GA6); eighths to tenths with NOAA's table"),
        "opaque_sky_cover": "GF1 opaque coverage as reported; eighths to tenths with NOAA's table",
        "visibility": "VIS, metres to km",
        "ceiling_height": "CIG, metres; unlimited is 77777",
        "liquid_precipitation": "1-hour totals of routine reports (AA1-AA4); a trace is 0 mm",
        "liquid_precipitation_quantity": "1 h wherever a 1-hour total was reported",
    }[name]
    return f"{how}; {hours} of {len(frame)} h reported, the rest stay missing"
