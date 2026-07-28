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
            ).dt.normalize(),
        )
        .filter(["date", "BRW_monthly"])
    )


def load_mps_shocks(path, sheet_name):
    """Return monthly Bauer-Swanson shocks with valid dates only."""
    return (
        pd.read_excel(path, sheet_name=sheet_name)
        .rename(columns={"Unnamed: 0": "date"})
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce").dt.normalize(),
        )
        .dropna(subset=["date"])
        .filter(["date", "MPS", "MPS_ORTH"])
    )


def load_mp1_shocks(path):
    """Return Identkurto MP1 shocks at their original event dates."""
    return (
        pd.read_csv(path)
        .assign(
            date=lambda x: pd.to_datetime(x.date, errors="coerce").dt.normalize(),
        )
        .dropna(subset=["date"])
        .filter(["date", "MP1"])
    )


def load_jarocinski_2024_standardized_shocks(path):
    """Return standardized Jarociński 2024 shocks on their FOMC calendar dates."""
    return (
        pd.read_csv(path)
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
            date=lambda x: pd.to_datetime(x.date, errors="coerce").dt.normalize(),
        )
        .dropna(subset=["date"])
    )


def load_jarocinski_2024_bp_shocks(path):
    """Return U1bp Jarociński 2024 shocks on their FOMC calendar dates."""
    return (
        pd.read_csv(path)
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
            date=lambda x: pd.to_datetime(x.date, errors="coerce").dt.normalize(),
        )
        .dropna(subset=["date"])
    )


def load_jarocinski_2020_shocks(path):
    """Return Jarociński-Karadi shocks on their FOMC calendar dates."""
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
            date=lambda x: pd.to_datetime(x.date, errors="coerce").dt.normalize(),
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


def first_non_missing(series):
    """Return the sole non-missing value after monthly duplicate-date validation."""
    values = series.dropna()
    if values.empty:
        return pd.NA
    return values.iloc[0]


def find_date_conflicts(df, source_name):
    """Return same-date, same-variable conflicts for one monthly source dataset."""
    conflicts = []
    columns = [column for column in df.columns if column != "date"]

    for date, group in df.groupby("date", sort=True):
        for column in columns:
            values = group[column].dropna().unique()
            if len(values) > 1:
                conflicts.append(
                    {
                        "date": date.strftime("%Y-%m-%d"),
                        "variable": column,
                        "values": values.tolist(),
                        "source": source_name,
                    },
                )

    return conflicts


def collapse_monthly_sources(sources):
    """Validate and collapse monthly sources without changing their values."""
    conflicts = [
        conflict
        for source_name, df in sources.items()
        for conflict in find_date_conflicts(df, source_name)
    ]

    if conflicts:
        print("Monthly same-date conflicts found; final output will not be saved:", flush=True)
        for conflict in conflicts:
            print(
                "  source={source} | date={date} | variable={variable} | "
                "values={values}".format(**conflict),
                flush=True,
            )
        raise ValueError(f"Found {len(conflicts)} monthly same-date variable conflicts.")

    collapsed = {}
    for source_name, df in sources.items():
        rows_before = len(df)
        columns = [column for column in df.columns if column != "date"]
        collapsed[source_name] = (
            df.groupby("date", as_index=False)
            .agg({column: first_non_missing for column in columns})
            .sort_values("date")
            .reset_index(drop=True)
        )
        rows_collapsed = rows_before - len(collapsed[source_name])
        print(
            f"{source_name}: collapsed {rows_collapsed} non-conflicting monthly duplicate-date rows.",
            flush=True,
        )

    return collapsed


def aggregate_daily_shocks(df, source_name):
    """Remove exact duplicates, then sum event-level shocks by calendar date."""
    rows_before = len(df)
    df_unique = df.drop_duplicates().copy()
    exact_duplicates_removed = rows_before - len(df_unique)
    shock_columns = [column for column in df_unique.columns if column != "date"]
    df_daily = (
        df_unique.groupby("date", as_index=False)[shock_columns]
        .sum(min_count=1)
        .sort_values("date")
        .reset_index(drop=True)
    )
    same_date_rows_collapsed = len(df_unique) - len(df_daily)

    print(
        f"{source_name}: removed {exact_duplicates_removed} exact duplicate rows; "
        f"collapsed {same_date_rows_collapsed} same-date event rows by summation.",
        flush=True,
    )

    return df_daily


def assert_unique_calendar_dates(df):
    """Return the final data after confirming one row per calendar date."""
    duplicated_dates = df.date.duplicated().sum()
    if duplicated_dates:
        raise ValueError(f"Final output has {duplicated_dates} duplicated calendar dates.")
    return df


def merge_shock_series(brw, mps, mp1, jarocinski_2024_standardized, jarocinski_2024_bp, jarocinski_2020):
    """Return all normalized shock series outer-joined on calendar date."""
    return (
        brw.merge(
            mps,
            on="date",
            how="outer",
            validate="1:1",
        )
        .merge(
            mp1,
            on="date",
            how="outer",
            validate="1:1",
        )
        .merge(
            jarocinski_2024_standardized,
            on="date",
            how="outer",
            validate="1:1",
        )
        .merge(
            jarocinski_2024_bp,
            on="date",
            how="outer",
            validate="1:1",
        )
        .merge(
            jarocinski_2020,
            on="date",
            how="outer",
            validate="1:1",
        )
        .sort_values("date")
        .reset_index(drop=True)
    )


def write_variable_guide(path):
    """Write the source, frequency, and date meaning for each output column."""
    path.write_text(
        """# `final_all_mp_shocks.csv` variables

All sources use one shared calendar-date `date` column. Time-of-day and timezone information are removed by normalizing every timestamp to midnight. For event-level sources, exact duplicate records are removed first and distinct intraday observations on the same calendar date are summed for each shock variable with `min_count=1`. Monthly variables are not altered. The final output has exactly one row per calendar date. A missing value means that source has no observation on that calendar date. Monthly and event-level observations may appear on separate rows because the merge is outer.

| Column | Description | Source | Frequency | Date meaning |
| --- | --- | --- | --- | --- |
| `date` | Shared calendar-date merge key. | All sources | Mixed | Date-only, normalized to midnight and saved as `YYYY-MM-DD`. |
| `BRW_monthly` | BRW monthly shock. | `brw-shock-series.csv` | Monthly | First day of the source month. |
| `MPS` | Monetary-policy surprise. | `monetary-policy-surprises-data.xlsx` (`Monthly (original)`) | Monthly | Source monthly observation date. |
| `MPS_ORTH` | Orthogonalized monetary-policy surprise. | `monetary-policy-surprises-data.xlsx` (`Monthly (original)`) | Monthly | Source monthly observation date. |
| `MP1` | Identkurto MP1 shock. | `identkurto_replicate/work/data.csv` | Daily event | Original event calendar day; multiple distinct same-day observations are summed, never converted to month-start. |
| `jarocinski_2024_u1_standardized` | `u1` from the standardized final output. | `U1s.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u2_standardized` | `u2` from the standardized final output. | `U1s.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u3_standardized` | `u3` from the standardized final output. | `U1s.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u4_standardized` | `u4` from the standardized final output. | `U1s.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u1_bp` | `u1` from the U1bp final output. | `U1bp.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u2_bp` | `u2` from the U1bp final output. | `U1bp.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u3_bp` | `u3` from the U1bp final output. | `U1bp.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2024_u4_bp` | `u4` from the U1bp final output. | `U1bp.csv` | Daily FOMC event | Original `Time` calendar day; distinct intraday observations are summed. |
| `jarocinski_2020_pc1` | `pc1` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | Daily FOMC event | Original `start` calendar day; distinct intraday observations are summed. |
| `jarocinski_2020_sp500` | `SP500` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | Daily FOMC event | Original `start` calendar day; distinct intraday observations are summed. |
| `jarocinski_2020_mp_pm` | `MP_pm` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | Daily FOMC event | Original `start` calendar day; distinct intraday observations are summed. |
| `jarocinski_2020_cbi_pm` | `CBI_pm` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | Daily FOMC event | Original `start` calendar day; distinct intraday observations are summed. |
| `jarocinski_2020_mp_median` | `MP_median` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | Daily FOMC event | Original `start` calendar day; distinct intraday observations are summed. |
| `jarocinski_2020_cbi_median` | `CBI_median` as supplied in the FOMC update. | `shocks_fed_jk_t.csv` | Daily FOMC event | Original `start` calendar day; distinct intraday observations are summed. |
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    # * MERGE ALL MONETARY-POLICY SHOCK SERIES #
    monthly_sources = collapse_monthly_sources(
        {
            "BRW / Wu-Bu-Rogers": load_brw_shocks(FILE_BRW),
            "Bauer-Swanson": load_mps_shocks(FILE_MPS, sheet_name=SHEET_MPS),
        },
    )
    df_shocks = merge_shock_series(
        monthly_sources["BRW / Wu-Bu-Rogers"],
        monthly_sources["Bauer-Swanson"],
        aggregate_daily_shocks(load_mp1_shocks(FILE_MP1), "Identkurto MP1"),
        aggregate_daily_shocks(
            load_jarocinski_2024_standardized_shocks(
                FILE_JAROCINSKI_2024_STANDARDIZED,
            ),
            "Jarocinski 2024 standardized",
        ),
        aggregate_daily_shocks(
            load_jarocinski_2024_bp_shocks(FILE_JAROCINSKI_2024_BP),
            "Jarocinski 2024 U1bp",
        ),
        aggregate_daily_shocks(
            load_jarocinski_2020_shocks(FILE_JAROCINSKI_2020),
            "Jarocinski-Karadi 2020 update",
        ),
    )
    df_shocks = assert_unique_calendar_dates(df_shocks)

    print(df_shocks.head(20), flush=True)

    # * SAVE MERGED SHOCK SERIES #
    df_shocks.to_csv(FILE_OUTPUT, index=False, date_format="%Y-%m-%d")
    write_variable_guide(FILE_VARIABLE_GUIDE)
    print(f"Saved to {FILE_OUTPUT}", flush=True)
    print(f"Saved variable guide to {FILE_VARIABLE_GUIDE}", flush=True)
