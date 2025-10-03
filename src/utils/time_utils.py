"""Time handling utilities for LiquidityModels.

This module centralises all timezone conversions to ensure that raw market
timestamps are normalised to a single canonical timezone (by default
``America/New_York``).  Keeping the conversion logic in one place makes it
simpler to write reliable ingestion and analytics code that is resilient to
Daylight Saving Time transitions.
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Optional, Tuple, Union
from zoneinfo import ZoneInfo

try:  # Optional dependency for callers that use pandas objects.
    import pandas as pd
except ImportError:  # pragma: no cover - pandas is an optional dependency.
    pd = None

TimestampLike = Union[datetime, "pd.Series", "pd.DatetimeIndex"]


def _coerce_zoneinfo(tz: Optional[Union[str, ZoneInfo]]) -> Optional[ZoneInfo]:
    """Return a :class:`ZoneInfo` instance for *tz* if provided."""

    if tz is None:
        return None
    if isinstance(tz, ZoneInfo):
        return tz
    if isinstance(tz, str):
        return ZoneInfo(tz)
    raise TypeError(f"Unsupported timezone value: {tz!r}")


def _localise_naive_datetime(ts: datetime, tz: ZoneInfo) -> datetime:
    """Attach timezone *tz* to naive datetime *ts* without conversion."""

    if ts.tzinfo is not None:
        return ts
    return ts.replace(tzinfo=tz)


def convert_timestamp_to_timezone(
    value: TimestampLike,
    *,
    target_tz: Union[str, ZoneInfo] = "America/New_York",
    source_tz: Optional[Union[str, ZoneInfo]] = None,
) -> TimestampLike:
    """Convert *value* to ``target_tz``.

    Parameters
    ----------
    value:
        ``datetime``, ``pandas.Series`` or ``pandas.DatetimeIndex`` holding the
        timestamps to convert.
    target_tz:
        The timezone the timestamps should be converted into.  Defaults to the
        US/Eastern market timezone (``America/New_York``).
    source_tz:
        Timezone of naive timestamps.  If *value* is timezone aware the
        parameter is ignored.  When omitted, naive timestamps are assumed to
        already be expressed in ``target_tz``.

    Returns
    -------
    A new object of the same type as *value* with all timestamps converted to
    ``target_tz``.
    """

    tz_target = _coerce_zoneinfo(target_tz)
    tz_source = _coerce_zoneinfo(source_tz) or tz_target

    if isinstance(value, datetime):
        timestamp = value
        if timestamp.tzinfo is None:
            timestamp = _localise_naive_datetime(timestamp, tz_source)
        return timestamp.astimezone(tz_target)

    if pd is None:
        raise TypeError(
            "pandas is required to convert timestamp collections; "
            "install pandas or pass a single datetime object."
        )

    if isinstance(value, pd.Series):
        if not pd.api.types.is_datetime64_any_dtype(value):
            raise TypeError("Series must contain datetime64 values")
        dt_index = pd.DatetimeIndex(value)
        converted_index = _convert_datetime_index(dt_index, tz_source, tz_target)
        return pd.Series(converted_index, index=value.index, name=value.name)

    if isinstance(value, pd.DatetimeIndex):
        return _convert_datetime_index(value, tz_source, tz_target)

    raise TypeError(f"Unsupported value type: {type(value)!r}")


def _convert_datetime_index(
    dt_index: "pd.DatetimeIndex",
    tz_source: ZoneInfo,
    tz_target: ZoneInfo,
) -> "pd.DatetimeIndex":
    """Convert a ``DatetimeIndex`` to ``tz_target`` using ``tz_source``."""

    if dt_index.tz is None:
        localised = dt_index.tz_localize(tz_source)
    else:
        localised = dt_index
    return localised.tz_convert(tz_target)


def ensure_series_timezone(
    series: "pd.Series",
    *,
    target_tz: Union[str, ZoneInfo] = "America/New_York",
    source_tz: Optional[Union[str, ZoneInfo]] = None,
) -> "pd.Series":
    """Ensure *series* is timezone-aware in ``target_tz``.

    This helper is intended for use at ingestion time, guaranteeing that all
    stored timestamps share a consistent timezone and remain DST safe.
    """

    if pd is None:
        raise TypeError("pandas is required to use ensure_series_timezone")
    if not isinstance(series, pd.Series):
        raise TypeError("series must be a pandas Series")
    converted = convert_timestamp_to_timezone(
        series,
        target_tz=target_tz,
        source_tz=source_tz,
    )
    return converted


def get_initial_balance_window(
    session: Union[date, datetime],
    *,
    session_start: time = time(9, 30),
    duration: timedelta = timedelta(hours=1),
    tz: Union[str, ZoneInfo] = "America/New_York",
) -> Tuple[datetime, datetime]:
    """Return the start and end datetimes of the Initial Balance period.

    Parameters
    ----------
    session:
        The trading session ``date`` (or ``datetime`` whose date will be used).
    session_start:
        Time of the session open in ``tz``.
    duration:
        Length of the Initial Balance window.  Defaults to one hour.
    tz:
        Timezone in which the session operates.  The default aligns with the US
        equities market (``America/New_York``).
    """

    tzinfo = _coerce_zoneinfo(tz) or ZoneInfo("America/New_York")
    session_date = session.date() if isinstance(session, datetime) else session
    start_dt = datetime.combine(session_date, session_start, tzinfo=tzinfo)
    end_dt = start_dt + duration
    return start_dt, end_dt
