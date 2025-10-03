"""Market data ingestion and analysis helpers."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from typing import Dict, Optional

import pandas as pd

from src.utils.time_utils import (
    ensure_series_timezone,
    get_initial_balance_window,
)


@dataclass(frozen=True)
class InitialBalancePeriod:
    """Represents the Initial Balance window for a trading session."""

    session: date
    start: datetime
    end: datetime
    observed_start: Optional[datetime]
    observed_end: Optional[datetime]

    @property
    def has_full_coverage(self) -> bool:
        """Return ``True`` when the observed window spans the full IB range."""

        return (
            self.observed_start is not None
            and self.observed_end is not None
            and self.observed_start <= self.start
            and self.observed_end >= self.end
        )


class MarketDataHandler:
    """Normalise raw market data and compute trading session metrics."""

    def __init__(
        self,
        *,
        timestamp_col: str = "timestamp",
        market_timezone: str = "America/New_York",
    ) -> None:
        self.timestamp_col = timestamp_col
        self.market_timezone = market_timezone

    def ingest_market_data(
        self,
        data: pd.DataFrame,
        *,
        source_timezone: Optional[str] = None,
        sort: bool = True,
    ) -> pd.DataFrame:
        """Return a copy of *data* with timestamps normalised to ``market_timezone``."""

        if not isinstance(data, pd.DataFrame):
            raise TypeError("data must be a pandas DataFrame")
        if self.timestamp_col not in data.columns:
            raise KeyError(
                f"'{self.timestamp_col}' column missing from provided data frame"
            )

        frame = data.copy()
        frame[self.timestamp_col] = ensure_series_timezone(
            frame[self.timestamp_col],
            target_tz=self.market_timezone,
            source_tz=source_timezone,
        )
        if sort:
            frame = frame.sort_values(self.timestamp_col)
        return frame

    def identify_initial_balance_periods(
        self,
        data: pd.DataFrame,
        *,
        session_start: time = time(9, 30),
        duration: timedelta = timedelta(hours=1),
        source_timezone: Optional[str] = None,
    ) -> Dict[date, InitialBalancePeriod]:
        """Identify the Initial Balance window for each trading session in *data*."""

        normalised = self.ingest_market_data(
            data,
            source_timezone=source_timezone,
            sort=False,
        )
        timestamps = normalised[self.timestamp_col]
        session_labels = timestamps.dt.tz_convert(self.market_timezone).dt.date

        ib_periods: Dict[date, InitialBalancePeriod] = {}
        for session_date, session_frame in normalised.groupby(session_labels):
            expected_start, expected_end = get_initial_balance_window(
                session_date,
                session_start=session_start,
                duration=duration,
                tz=self.market_timezone,
            )
            session_ts = session_frame[self.timestamp_col].dt.tz_convert(
                self.market_timezone
            )
            mask = session_ts.between(expected_start, expected_end, inclusive="both")
            if mask.any():
                observed_start = session_ts[mask].min()
                observed_end = session_ts[mask].max()
            else:
                observed_start = None
                observed_end = None

            ib_periods[session_date] = InitialBalancePeriod(
                session=session_date,
                start=expected_start,
                end=expected_end,
                observed_start=observed_start,
                observed_end=observed_end,
            )

        return ib_periods
