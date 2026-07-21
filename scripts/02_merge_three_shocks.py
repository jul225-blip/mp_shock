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
FILE_MPS = DIR_RAW / "monetary-policy-surprises-data.xlsx"  # Bauer-Swanson monthly shocks
FILE_MP1 = DIR_RAW / "identkurto_replicate/work/data.csv"  # Identkurto MP1 event shocks
FILE_JAROCINSKI_2024_STANDARDIZED = DIR_RAW / "U1s.csv"  # Jarociński 2024 standardized shocks
FILE_JAROCINSKI_2024_BP = DIR_RAW / "U1bp.csv"  # Jarociński 2024 U1bp shocks
FILE_JAROCINSKI_2020 = DIR_RAW / "shocks_fed_jk_t.csv"  # Jarociński-Karadi FOMC update
SHEET_MPS = "Monthly (original)"  # Source worksheet with monthly observations
MONTH_PATTERN = r"^\d{4}m\d{1,2}$"  # BRW month format, e.g. 1994m1
FILE_OUTPUT = DIR_CLEAN / "final_all_mp_shocks.csv"  # Combined monthly and event-level shocks
FILE_VARIABLE_GUIDE = DIR_CLEAN / "final_all_mp_shocks_variables.md"  # Output column guide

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
    """Return monthly Bauer-Swanson shocks with valid dates only."""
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
    """Return Identkurto MP1 shocks at their original event dates."""
    return (
        pd.read_csv(path)
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce"),
        )
        .dropna(subset=["date"])
        .filter(["date", "MP1"])
    )


def load_jarocinski_2024_shocks(path_standardized, path_bp):
    """Return Jarociński 2024 shocks at their original FOMC-event timestamps."""
    standardized = (
        pd.read_csv(path_standardized)
        .rename(
            columns={
                "Time": "date",
                "u1": "jarocinski_2024_u1_standardized",
                "u2": "jarocinski_2024_u2_standardized",
                "u3": "jarocinski_2024_u3_standardized",
                "u4": "jarocinski_2024_u4_standardized",
            },
        )
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce"),
        )
        .dropna(subset=["date"])
    )
    bp = (
        pd.read_csv(path_bp)
        .rename(
            columns={
                "Time": "date",
                "u1": "jarocinski_2024_u1_bp",
                "u2": "jarocinski_2024_u2_bp",
                "u3": "jarocinski_2024_u3_bp",
                "u4": "jarocinski_2024_u4_bp",
            },
        )
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce"),
        )
        .dropna(subset=["date"])
    )
    return (
        standardized.merge(
            bp,
            on="date",
            how="outer",
            validate="1:1",
        )
        .sort_values("date")
        .reset_index(drop=True)
    )


def load_jarocinski_2020_shocks(path):
    """Return Jarociński-Karadi update shocks at their FOMC-event timestamps."""
    return (
        pd.read_csv(path)
        .rename(
            columns={
                "start": "date",
                "pc1": "jarocinski_2020_pc1",
                "SP500": "jarocinski_2020_sp500",
                "MP_pm": "jarocinski_2020_mp_pm",
                "CBI_pm": "jarocinski_2020_cbi_pm",
                "MP_median": "jarocinski_2020_mp_median",
                "CBI_median": "jarocinski_2020_cbi_median",
            },
        )
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce"),
        )
        .dropna(subset=["date"])
        .filter(
            [
                "date",
                "jarocinski_2020_pc1",
                "jarocinski_2020_sp500",
                "jarocinski_2020_mp_pm",
                "jarocinski_2020_cbi_pm",
                "jarocinski_2020_mp_median",
                "jarocinski_2020_cbi_median",
            ],
        )
    )


def merge_shock_series(brw, mps, mp1, jarocinski_2024, jarocinski_2020):
    """Return all monetary-policy shock series joined on their supplied dates."""
    return (
        brw.merge(
            mps,
            on="date",
            how="outer",
            validate="1:1",
        )
        # MP1 retains its unique original event dates rather than being aggregated monthly.
        .merge(
            mp1,
            on="date",
            how="outer",
            validate="1:1",
        )
        # Jarociński series retain their original FOMC timestamps and are unique by date.
        .merge(
            jarocinski_2024,
            on="date",
            how="outer",
            validate="m:1",
        )
        .merge(
            jarocinski_2020,
            on="date",
            how="outer",
            validate="m:1",
        )
        .sort_values("date")
        .reset_index(drop=True)
    )


def write_variable_guide(path):
    """Write the source, frequency, and date meaning for each output column."""
    path.write_text(
        """# `final_all_mp_shocks.csv` variables

All series are outer-merged on `date`; a missing value means that source has no observation at that exact key. Monthly series use the first calendar day of the month at midnight. MP1 retains its original FOMC/event dates, and Jarociński series retain their source FOMC-event timestamps. Monthly and event-level rows may appear separately because the merge is outer.

| Column | Description | Source | Frequency | Date meaning |
| --- | --- | --- | --- | --- |
| `date` | Merge key. | All sources | Mixed | Month-start timestamp for BRW, Bauer-Swanson, and MP1; original FOMC-event timestamp for Jarociński data. |
| `BRW_monthly` | BRW monthly shock. | `brw-shock-series.csv` | Monthly | First day of the source month. |
| `MPS` | Monetary-policy surprise. | `monetary-policy-surprises-data.xlsx` (`Monthly (original)`) | Monthly | Source monthly observation date. |
| `MPS_ORTH` | Orthogonalized monetary-policy surprise. | `monetary-policy-surprises-data.xlsx` (`Monthly (original)`) | Monthly | Source monthly observation date. |
| `MP1` | Identkurto MP1 shock. | `identkurto_replicate/work/data.csv` | Original FOMC/event-date level | Original source event date; never converted to month-start. |
| `jarocinski_2024_u1_standardized` | `u1` from the standardized final output. | `U1s.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u2_standardized` | `u2` from the standardized final output. | `U1s.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u3_standardized` | `u3` from the standardized final output. | `U1s.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u4_standardized` | `u4` from the standardized final output. | `U1s.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u1_bp` | `u1` from the U1bp final output. | `U1bp.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u2_bp` | `u2` from the U1bp final output. | `U1bp.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u3_bp` | `u3` from the U1bp final output. | `U1bp.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2024_u4_bp` | `u4` from the U1bp final output. | `U1bp.csv` | FOMC event | Original `Time` timestamp. |
| `jarocinski_2020_pc1` | `pc1` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | FOMC event | Original `start` timestamp. |
| `jarocinski_2020_sp500` | `SP500` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | FOMC event | Original `start` timestamp. |
| `jarocinski_2020_mp_pm` | `MP_pm` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | FOMC event | Original `start` timestamp. |
| `jarocinski_2020_cbi_pm` | `CBI_pm` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | FOMC event | Original `start` timestamp. |
| `jarocinski_2020_mp_median` | `MP_median` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | FOMC event | Original `start` timestamp. |
| `jarocinski_2020_cbi_median` | `CBI_median` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | FOMC event | Original `start` timestamp. |
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    # * MERGE ALL MONETARY-POLICY SHOCK SERIES #
    df_shocks = merge_shock_series(
        load_brw_shocks(FILE_BRW),
        load_mps_shocks(FILE_MPS, sheet_name=SHEET_MPS),
        load_mp1_shocks(FILE_MP1),
        load_jarocinski_2024_shocks(
            FILE_JAROCINSKI_2024_STANDARDIZED,
            FILE_JAROCINSKI_2024_BP,
        ),
        load_jarocinski_2020_shocks(FILE_JAROCINSKI_2020),
    )

    print(df_shocks.head(20), flush=True)

    # * SAVE MERGED SHOCK SERIES #
    df_shocks.to_csv(FILE_OUTPUT, index=False)
    write_variable_guide(FILE_VARIABLE_GUIDE)
    print(f"Saved to {FILE_OUTPUT}", flush=True)
    print(f"Saved variable guide to {FILE_VARIABLE_GUIDE}", flush=True)
