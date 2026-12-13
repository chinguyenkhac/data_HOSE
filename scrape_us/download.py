"""Cào OHLCV ngày (Yahoo, chưa điều chỉnh + Adj Close) 2015-01-01 -> nay cho universe.csv. Resume theo mã."""
import pathlib, time, pandas as pd, yfinance as yf
R = pathlib.Path("data_us_sp500/raw"); R.mkdir(parents=True, exist_ok=True)
u = pd.read_csv("data_us_sp500/universe.csv")
log = []
for t, y in zip(u.ticker, u.yahoo):
    f = R / f"{t}.csv"
    if f.exists(): continue
    try:
        d = yf.download(y, start="2015-01-01", progress=False, auto_adjust=False, threads=False)
        if d is None or d.empty: log.append((t, "empty")); continue
        d.columns = [c[0] for c in d.columns]
        d.index.name = "date"; d.to_csv(f); log.append((t, "ok"))
    except Exception as e:
        log.append((t, f"ERR {e}"))
    time.sleep(0.3)
pd.DataFrame(log, columns=["ticker", "status"]).to_csv("data_us_sp500/download_log.csv", index=False)
print(pd.Series([s.split()[0] for _, s in log]).value_counts())
