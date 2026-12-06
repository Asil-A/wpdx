# Water point functionality: WPdx+ (DMML project)

Group project for Data Mining & Machine Learning (Griffith College Dublin, 2026).
Topic: predicting which rural water points are not working (SDG 6), using the Water Point Data Exchange Plus (WPdx+) dataset.

## Structure
```
wpdx-project/
├── notebooks/wpdx_analysis.ipynb  main analysis (run top to bottom; saved with outputs)
├── data/raw/                      dated snapshots (not edited by hand)
│   ├── wpdx_plus_<date>.csv.gz      full dataset, gzip-compressed CSV
│   └── wpdx_plus_<date>.meta.json   source, licence, rows/cols, SHA-256 checksums
├── data/interim/                  cached Parquet created by the notebook (git-ignored)
├── scripts/fetch_wpdx.py          re-downloads a new dated snapshot (stdlib only)
├── report/                        LaTeX report (synced with Overleaf); figures/ saved by the notebook
├── docs/
│   ├── PLAN.md                    research question, task split, timeline
│   ├── DATA_NOTES.md              verified profiling findings: target, leakage, quality issues
│   └── WPdx_User_Guide_March2022.pdf
└── requirements.txt               Python 3.14.8, pinned packages
```

## Running the notebook
```
pip install -r requirements.txt
jupyter nbconvert --to notebook --execute --inplace notebooks/wpdx_analysis.ipynb   # or open it in Jupyter / VS Code
```
The first run reads the 545 MB CSV and caches `data/interim/wpdx_raw.parquet` (~40 s in total); later runs use the cache. Random seed: 42.

## Getting the data
Either use the snapshot in `data/raw/` (preferred, so we both work on identical data), or create a new one:
```
python scripts/fetch_wpdx.py                       # downloads ~545 MB; the WPdx export server can be slow
python scripts/fetch_wpdx.py --from-file my.csv    # snapshot a CSV you downloaded manually from the portal
```
The script keeps a snapshot only if its row count matches the live API count.

Load in pandas (no unzipping needed):
```python
import pandas as pd
df = pd.read_csv("data/raw/wpdx_plus_2026-12-02.csv.gz", low_memory=False)
df.columns = df.columns.str.lstrip("#").str.strip().str.lower()
```

Check the file arrived intact by comparing its SHA-256 with `gzip_sha256` in the `.meta.json`:
- Windows: `certutil -hashfile data\raw\wpdx_plus_2026-12-02.csv.gz SHA256`
- macOS/Linux: `shasum -a 256 data/raw/wpdx_plus_2026-12-02.csv.gz`

**Read `docs/DATA_NOTES.md` before modelling.** `status_clean` is mislabelled, and several columns leak the target.

## Licence
WPdx data: CC BY-SA (as published by WPdx on HDX). Providers license their data to WPdx under CC BY 4.0.
Attribution: Water Point Data Exchange (WPdx), Global Water Challenge, https://data.waterpointdata.org/dataset/eqje-vguj
