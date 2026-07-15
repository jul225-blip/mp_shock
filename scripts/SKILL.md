---
name: pandas-chained-pipeline-style
description: Use whenever writing or editing a Python data-processing, cleaning, panel/feature-building, or analysis script that uses pandas/numpy — new pipeline stages, aggregation or reshaping helpers, or ETL glue. Captures a method-chaining-first coding style (Org-mode section banners, one parenthesized `.pipe()`/`.assign()` chain per step, named aggregation, `validate=` on merges, verb-first naming) so new code reads as if written by the same author. Generic and portable across projects.
---

# Pandas chained-pipeline style

A house style for pandas/numpy data scripts. The goal is code that reads top-to-bottom as
a sequence of named transformations, each expressed as a single parenthesized method
chain, with the *why* in comments and the *what* in the function name. When writing or
editing such a script, match these patterns rather than defaulting to generic pandas
(no scattered intermediate variables, no positional `.agg({...})`, no bare `df[cols]`).

## File skeleton

Scripts follow a fixed top-to-bottom layout, delimited by Org-mode-style banners:

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

# * PREAMBLE #
import os
import numpy as np
import pandas as pd
from pathlib import Path
# stdlib first, then third-party, then pathlib/datetime last

# * SET DIRECTORIES #
DIR_IN = Path("data/raw")
DIR_OUT = Path("data/clean")
DIR_OUT.mkdir(parents=True, exist_ok=True)

# * PARAMETERS #
MIN_COUNT = 5          # drop groups with fewer than this many rows
MAX_GAP_DAYS = 21.0    # spans longer than this are flagged as suspect

# * FUNCTIONS #
def verb_phrase(df, ...):
    ...

# * STAGE N: DESCRIPTIVE NAME #   (only for genuinely multi-stage pipelines)
...

if __name__ == "__main__":
    # * RUN PIPELINE #   (or BUILD PANEL / CLEAN DATA / ESTIMATE — name it for the job)
    ...
```

- **Section banners are `# * NAME #`** — all-caps, leading asterisk, hash-delimited.
  Use them to divide every script into PREAMBLE / SET DIRECTORIES / PARAMETERS /
  FUNCTIONS / optional numbered STAGE blocks / the `__main__` driver. Not `###` or
  `# ---` markdown banners.
- **No `main()` function, no argparse** by default. The `if __name__ == "__main__":`
  block *is* the driver: it reads inputs, chains them through the functions defined
  above, and writes outputs as flat module-level statements. Only add a CLI when asked.
- Re-run parameters that change between runs (a date, a month, an input path) live as
  plain assignments at the top, edited in place per run — not exposed as flags.

## Method chaining is the default

Nearly every transformation is **one parenthesized chain per logical step**, not a
series of reassigned intermediates:

```python
df = (
    pd.read_parquet(fn, columns=[...])
    .query("status in @keep_statuses")
    .dropna(subset=["lat", "lon"])
    .assign(
        length=lambda x: x.bow.fillna(0) + x.stern.fillna(0),
        beam=lambda x: x.port.fillna(0) + x.starboard.fillna(0),
        area=lambda x: x.length * x.beam,          # references length/beam from this same .assign
    )
    .rename(columns={"ID": "id", "TS": "time"})
    .filter(["id", "time", "area"])                # select + reorder final columns
    .sort_values(["id", "time"])
    .reset_index(drop=True)
)
```

Rules that recur — follow them:

- **`.assign(col=lambda x: ...)` for every derived column.** Later columns in the same
  `.assign()` may reference earlier ones by their new name (pandas evaluates kwargs in
  order) — use that instead of splitting into multiple `.assign()` calls.
- **`.filter([...])` to select/reorder** the final column set, not `df[cols]`.
- **`.query("expr")` with `@local_var`** for row filters. Numeric ranges read as
  chained comparisons with underscore-grouped literals: `"100_000_000 <= id <= 999_999_999"`.
- **One method per line**, trailing comma on multi-arg calls, whenever a single line
  would run long. Keep the whole chain inside one set of parentheses.
- **Multi-stage pipelines compose with `.pipe()`.** Each stage is its own top-level
  function; the driver threads them: `df.pipe(clean).pipe(aggregate).pipe(classify)`
  or `df.pipe(build_panel, shocks=shocks, key="pair_id")`. Don't call stages as
  separate imperative statements when a `.pipe()` chain reads cleanly.

## Naming

- **Functions: `snake_case`, verb-first**, named for what they *produce or do*, not how
  — `load_ports`, `build_tree`, `assign_nearest`, `detect_visits`, `aggregate_to_daily`,
  `classify_groups`, `zero_fill_panel`.
- **Private/internal helpers get a leading underscore** — `_pair_consecutive`,
  `_haversine_km`, `_match_window`. These are the building blocks the public stage
  functions call.
- **DataFrames: `df`, or `df_<noun>`** (`df_visits`, `df_daily`, `df_agg`), or a bare
  `<noun>` when unambiguous (`ports`, `pairs`, `meetings`, `skeleton`).
- **Constants: `ALL_CAPS`** at module top under `# * PARAMETERS #`, each with an inline
  `#` comment giving units/meaning: `MAX_SPEED_KN = 25.0  # implied speed above this is impossible`.
- **Column renames go through an explicit `.rename(columns={...})` dict** mapping raw
  vendor names (often `CamelCase`/`Title_Case`) to project `snake_case`, usually right
  after the read.

## Merges and aggregation

- **Always pass `validate=` on merges** once you know the cardinality — `"1:1"`, `"1:m"`,
  `"m:1"`. It documents intent and fails loudly when the assumption breaks:
  `.merge(meta, on="id", how="left", validate="m:1")`.
- **Named aggregation** in `.groupby(...).agg(...)`, never positional dicts or post-hoc
  renaming: `.agg(n=("time", "size"), avg_days=("transit_days", "mean"))`.
- **Row classification via `np.select(conditions, choices, default=...)`**, with the
  `conditions` and `choices` lists built explicitly just above the call — not a ladder
  of nested `np.where`.
- **Skeleton / zero-fill tables via `.merge(other, how="cross")`**, built from small
  deduplicated frames (`pairs`, `periods`, `offsets`) rather than a manual `itertools`
  product. Fill structural gaps with real defaults (`fillna(0)` where "no rows" means
  "zero", left `NaN` where an average is genuinely undefined) — and say which in a comment.

## Comments and docstrings

- **Docstrings are short** (1–3 lines), present tense, describing *what the function
  returns* plus any non-obvious behavior — not a formal Args/Returns block.
- **Inline comments explain *why***, especially edge cases and caveats:
  `# handles the edge case where a group has only one row`,
  `# last row of each group drops out after the shifted self-merge`.
- **Flag deliberately-unhandled cases with a `#!NOTE:` prefix** so a future reader (or a
  future you) sees what was skipped on purpose: `#!NOTE: id may map to multiple entities
  (rare — ignored for now)`. Use this for anything you chose not to handle.
- **When a design choice was confirmed with a human, say so** in the comment/docstring
  so it doesn't get silently "fixed" later.

## Misc conventions

- **`pathlib.Path` for all paths**, composed with `/`: `DIR_OUT / "sub" / f"{name}.parquet"`
  — not `os.path.join` or string concatenation.
- **Free large intermediates explicitly** right after the `concat`/write that consumes
  them: `del df_parts`.
- **Progress logging is plain `print(f"...", flush=True)`** inside loops over chunks/days
  — no logging framework unless asked.
- **Hand-roll small numeric helpers** (haversine, a distance, a rate) with
  `np.radians`/`np.sin`/`np.cos` rather than adding a geo/stats dependency for a one-off.
- **Build lookup maps once at module level** as dicts/sets and reuse them, rather than
  recomputing per call.
- **Bind loop/closure variables as default args** to freeze their value at definition
  time inside a lambda: `.assign(anchor=lambda x, w=w: x.date - pd.Timedelta(days=7 * w))`.
