"""Ghép ohlcv_raw/*.csv thành các bảng ngày x mã (cùng trục ngày/cột với prices.csv) + kiểm tra."""
import pathlib, numpy as np, pandas as pd
ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data_hose"
P = pd.read_csv(D / "prices.csv", index_col=0, parse_dates=True)
V = pd.read_csv(D / "volumes.csv", index_col=0, parse_dates=True)
frames = {k: {} for k in ["open", "high", "low", "close", "volume"]}
for f in (ROOT / "ohlcv_raw").glob("*.csv"):
    if f.name.startswith("_"): continue
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    for k in frames: frames[k][f.stem] = d[k]
out = {k: pd.DataFrame(v).reindex(index=P.index, columns=P.columns) for k, v in frames.items()}
names = {"open": "opens", "high": "highs", "low": "lows", "close": "closes_vci", "volume": "volumes_vci"}
rep = []
for k, df in out.items():
    df.index.name = "date"; df.to_csv(D / f"{names[k]}.csv", float_format="%.6g")
# kiểm: close vs prices, tỉ lệ đơn vị, volume vs volumes.csv, ràng buộc OHLC
m = P.notna() & out["close"].notna()
ratio = (P / out["close"])[m]
rep.append(f"ô có close ở cả hai nguồn: {int(m.sum().sum())}; chỉ prices.csv: {int((P.notna()&out['close'].isna()).sum().sum())}; chỉ VCI: {int((P.isna()&out['close'].notna()).sum().sum())}")
rep.append(f"P/close_vci: median={np.nanmedian(ratio.values):.4f}, tỉ lệ ô |tỉ-1000|<1e-3*1000: {np.mean(np.abs(ratio.values-1000)<1):.4f}")
mv = V.notna() & out["volume"].notna()
vr = (V / out["volume"])[mv]
rep.append(f"volume cũ/mới: tỉ lệ ô bằng nhau {np.mean(np.isclose(vr.values,1)):.4f}")
o, h, l, c = (out[k] for k in ["open", "high", "low", "close"])
bad = ((l > np.minimum(o, c) + 1e-9) | (h < np.maximum(o, c) - 1e-9)).sum().sum()
rep.append(f"ô vi phạm low<=min(o,c), max(o,c)<=high: {int(bad)}")
(D / "OHLCV_QA.txt").write_text("\n".join(rep) + "\n")
print("\n".join(rep))
