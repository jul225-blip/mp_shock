#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# * PREAMBLE #
from pathlib import Path

import pandas as pd

# * SET DIRECTORIES #
DIR_RAW = Path("data/raw")
DIR_CLEAN = Path("data/clean")
DIR_CLEAN.mkdir(parents=True, exist_ok=True)

# * PARAMETERS #
FILE_BRW = DIR_RAW / "brw-shock-series.csv"  # Barnichon-Roberts-Wu monthly shocks
FILE_MPS = DIR_RAW / "monetary-policy-surprises-data.xlsx"  # Monthly MPS workbook
FILE_MP1 = DIR_RAW / "identkurto_replicate/work/data.csv"  # Event-level MP1 shocks
SHEET_MPS = "Monthly (original)"  # Source worksheet with monthly observations
MONTH_PATTERN = r"^\d{4}m\d{1,2}$"  # BRW month format, e.g. 1994m1
FILE_OUTPUT = DIR_CLEAN / "final_three_mp_shocks.csv"  # Merged shock series

# * FUNCTIONS #
def load_brw_shocks(path):
    """Return monthly BRW shocks with a month-start date."""
    return (
        pd.read_csv(path)
        .assign(
            new_month=lambda x: x.month.astype(str).str.strip(),
        )
        .query("new_month.str.match(@MONTH_PATTERN, na=False)", engine="python")
        .assign(
            date=lambda x: pd.to_datetime(
                x.new_month.str.replace("m", "-", regex=False) + "-01",
            ),
        )
        .filter(["date", "BRW_monthly"])
    )


def load_mps_shocks(path, sheet_name):
    """Return monthly MPS shocks with valid dates only."""
    return (
        pd.read_excel(path, sheet_name=sheet_name)
        .rename(columns={"Unnamed: 0": "date"})
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce"),
        )
        .dropna(subset=["date"])
        .filter(["date", "MPS", "MPS_ORTH"])
    )


def load_mp1_shocks(path):
    """Return event-level MP1 shocks indexed by their calendar month."""
    return (
        pd.read_csv(path)
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce"),
        )
        .dropna(subset=["date"])
        .assign(
            date=lambda x: x.date.dt.to_period("M").dt.to_timestamp(),
        )
        .filter(["date", "MP1"])
    )


def merge_shock_series(brw, mps, mp1):
    """Return the three shock sources joined on calendar month."""
    return (
        brw.merge(
            mps,
            on="date",
            how="outer",
            validate="1:1",
        )
        # Multiple MP1 events can occur in a month, so retain every event-level row.
        .merge(
            mp1,
            on="date",
            how="outer",
            validate="1:m",
        )
    )


if __name__ == "__main__":
    # * MERGE THREE MONETARY-POLICY SHOCK SERIES #
    df_shocks = (
        merge_shock_series(
            load_brw_shocks(FILE_BRW),
            load_mps_shocks(FILE_MPS, sheet_name=SHEET_MPS),
            load_mp1_shocks(FILE_MP1),
        )
    )

    print(df_shocks.head(20), flush=True)

    # * SAVE MERGED SHOCK SERIES #
    df_shocks.to_csv(FILE_OUTPUT, index=False)
    print(f"Saved to {FILE_OUTPUT}", flush=True)
