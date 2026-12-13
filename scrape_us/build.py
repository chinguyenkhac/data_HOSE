import pathlib, pandas as pd
R = pathlib.Path("data_us_sp500"); u = pd.read_csv(R/"universe.csv")
fr = {k: {} for k in ["Open","High","Low","Close","Adj Close","Volume"]}
for f in (R/"raw").glob("*.csv"):
    d = pd.read_csv(f, index_col=0, parse_dates=True)
    for k in fr: fr[k][f.stem] = d[k]
for k, v in fr.items():
    pd.DataFrame(v).sort_index().to_csv(R/f"{k.lower().replace(' ','_')}.csv", float_format="%.6g")
have = set(fr["Close"]); u["has_data"] = u.ticker.isin(have)
u.to_csv(R/"universe.csv", index=False)
c = pd.DataFrame(fr["Close"])
print(u.groupby(["status","has_data"]).size().to_string()); print(c.shape, c.index.min(), c.index.max())
f = c.apply(lambda s: s.first_valid_index()); l = c.apply(lambda s: s.last_valid_index())
print("mã có data nhưng last<2026-12-01:", int((l<"2026-12-01").sum()), "; first>2015-01-10:", int((f>"2015-01-10").sum()))
