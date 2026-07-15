import pandas as pd
from pathlib import Path
brw_path1 = "data/raw/brw-shock-series.csv"
brw = pd.read_csv(brw_path)
print(brw.head())

brw_path2 = "data/raw/monetary-policy-surprises-data.xlsx"
brw2 = pd.read_excel(brw_path2)
print(brw2.head())

brw_path3 = "data/raw/identkurto_replicate/work/data.csv"
brw3 = pd.read_csv(brw_path3)
print(brw3.head())