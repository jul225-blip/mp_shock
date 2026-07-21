# `final_all_mp_shocks.csv` variables

All series are outer-merged on `date`; a missing value means that source has no observation at that exact key. Monthly series use the first calendar day of the month at midnight. Jarociński series retain their source FOMC-event timestamps and are not aggregated.

| Column | Description | Source | Frequency | Date meaning |
| --- | --- | --- | --- | --- |
| `date` | Merge key. | All sources | Mixed | Month-start timestamp for BRW, Bauer-Swanson, and MP1; original FOMC-event timestamp for Jarociński data. |
| `BRW_monthly` | BRW monthly shock. | `brw-shock-series.csv` | Monthly | First day of the source month. |
| `MPS` | Monetary-policy surprise. | `monetary-policy-surprises-data.xlsx` (`Monthly (original)`) | Monthly | Source monthly observation date. |
| `MPS_ORTH` | Orthogonalized monetary-policy surprise. | `monetary-policy-surprises-data.xlsx` (`Monthly (original)`) | Monthly | Source monthly observation date. |
| `MP1` | Identkurto MP1 shock. | `identkurto_replicate/work/data.csv` | Event source, represented monthly | First day of the event's calendar month. |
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
