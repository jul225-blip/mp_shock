# `final_all_mp_shocks.csv` variables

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
