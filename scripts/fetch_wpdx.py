"""Create a dated snapshot of the WPdx+ dataset (Water Point Data Exchange Plus).

Usage:
  python scripts/fetch_wpdx.py                      # download from the WPdx portal (~545 MB CSV)
  python scripts/fetch_wpdx.py --from-file PATH.csv # snapshot a CSV you already downloaded from SOURCE_URL

Output: data/raw/wpdx_plus_<YYYY-MM-DD>.csv.gz     gzip of the exact CSV bytes served by the portal
        data/raw/wpdx_plus_<YYYY-MM-DD>.meta.json  source, licence, retrieval time, rows/cols, SHA-256
The snapshot is only kept if its row count matches the live API count (checked when online).
Standard library only (uses curl if it is installed, because it copes better with the slow export server).
"""
import argparse, csv, datetime as dt, gzip, hashlib, json, pathlib, shutil, subprocess, urllib.request

SOURCE_URL = "https://data.waterpointdata.org/api/views/eqje-vguj/rows.csv?accessType=DOWNLOAD"
COUNT_URL = "https://data.waterpointdata.org/resource/eqje-vguj.json?$select=count(*)"
DATASET_PAGE = "https://data.waterpointdata.org/dataset/Water-Point-Data-Exchange-Plus-WPdx-/eqje-vguj"
LICENCE = ("CC BY-SA (as listed by Water Point Data Exchange on HDX, e.g. "
           "https://data.humdata.org/dataset/wpdx_nga); providers license data to WPdx under CC BY 4.0")

ap = argparse.ArgumentParser()
ap.add_argument("--from-file", type=pathlib.Path, help="existing CSV downloaded from SOURCE_URL")
args = ap.parse_args()

out_dir = pathlib.Path(__file__).resolve().parent.parent / "data" / "raw"
out_dir.mkdir(parents=True, exist_ok=True)

# 1. Get the raw CSV.
if args.from_file:
    raw_csv = args.from_file
    retrieved = dt.datetime.fromtimestamp(raw_csv.stat().st_mtime, dt.timezone.utc)
    print(f"Using existing file {raw_csv} (downloaded {retrieved.isoformat(timespec='seconds')})")
else:
    raw_csv = out_dir / "wpdx_plus_download.csv.part"
    print(f"Downloading {SOURCE_URL}")
    if shutil.which("curl"):
        subprocess.run(["curl", "-L", "--fail", "--retry", "5", "--retry-all-errors", "-o", str(raw_csv), SOURCE_URL], check=True)
    else:
        with urllib.request.urlopen(SOURCE_URL, timeout=600) as resp, open(raw_csv, "wb") as fh:
            shutil.copyfileobj(resp, fh, 1 << 20)
    retrieved = dt.datetime.now(dt.timezone.utc)

# 2. Count rows with the csv module (free-text fields contain quoted newlines, so line counts are wrong).
csv.field_size_limit(1_000_000_000)  # some water_point_history JSON cells exceed the 131 kB default
with open(raw_csv, encoding="utf-8", newline="") as fh:
    reader = csv.reader(fh)
    header = next(reader)
    n_rows = sum(1 for _ in reader)
print(f"File: {n_rows:,} rows x {len(header)} columns")

try:
    api_rows = int(json.load(urllib.request.urlopen(COUNT_URL, timeout=60))[0]["count_1"])
    print(f"API currently reports {api_rows:,} rows")
    if api_rows != n_rows:
        raise SystemExit("Row count mismatch: the download is incomplete or the dataset changed. Re-download.")
except OSError as e:
    api_rows = None
    print(f"Could not reach API to cross-check row count ({e}); continuing.")

# 3. Compress and checksum.
stamp = retrieved.date().isoformat()
gz_path = out_dir / f"wpdx_plus_{stamp}.csv.gz"
sha_raw, n_bytes = hashlib.sha256(), 0
with open(raw_csv, "rb") as src, gzip.open(gz_path, "wb", compresslevel=6) as gz:
    while chunk := src.read(1 << 20):
        sha_raw.update(chunk); gz.write(chunk); n_bytes += len(chunk)
sha_gz = hashlib.sha256(gz_path.read_bytes()).hexdigest()
if not args.from_file:
    raw_csv.unlink()

meta = {
    "dataset": "Water Point Data Exchange Plus (WPdx+)",
    "dataset_page": DATASET_PAGE,
    "source_url": SOURCE_URL,
    "licence": LICENCE,
    "attribution": "Water Point Data Exchange (WPdx), Global Water Challenge",
    "retrieved_utc": retrieved.isoformat(timespec="seconds"),
    "rows": n_rows,
    "api_rows_at_snapshot": api_rows,
    "columns": len(header),
    "column_names": header,
    "raw_csv_bytes": n_bytes,
    "raw_csv_sha256": sha_raw.hexdigest(),
    "gzip_file": gz_path.name,
    "gzip_sha256": sha_gz,
}
gz_path.with_name(f"wpdx_plus_{stamp}.meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
print(f"Done: {gz_path} ({gz_path.stat().st_size/1e6:,.1f} MB)")
