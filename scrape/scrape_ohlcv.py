"""Cào OHLCV ngày của các mã trong data_hose/prices.csv từ API công khai VCI
(cùng nguồn vnstock source="VCI"). Resume được: mã đã có ohlcv_raw/{ticker}.csv sẽ bỏ qua.
Chạy từ gốc repo:  python scrape/scrape_ohlcv.py [--workers 4]"""
import argparse, sys, time, pathlib
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import vci_client as vci

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "ohlcv_raw"
ap = argparse.ArgumentParser()
ap.add_argument("--workers", type=int, default=4)
ap.add_argument("--start", default="2015-01-01")
ap.add_argument("--end", default="2026-11-10")
a = ap.parse_args()
RAW.mkdir(exist_ok=True)
tickers = list(pd.read_csv(ROOT / "data_hose/prices.csv", nrows=0).columns[1:])

def one(t):
    f = RAW / f"{t}.csv"
    if f.exists():
        return t, "cached", 0
    try:
        d = vci.history(t, a.start, a.end)
    except Exception as e:
        return t, f"ERR {e}", 0
    d.to_csv(f, index=False)
    time.sleep(0.2)
    return t, "ok" if len(d) else "empty", len(d)

with ThreadPoolExecutor(a.workers) as ex:
    log = list(ex.map(one, tickers))
pd.DataFrame(log, columns=["ticker", "status", "rows"]).to_csv(RAW / "_log.csv", index=False)
print(pd.Series([s.split()[0] for _, s, _ in log]).value_counts())
