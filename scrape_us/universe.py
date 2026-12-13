"""Universe S&P 500 từ Wikipedia: mã hiện tại + mã bị loại từ 2015 (bảng thay đổi ở trang Historical components)."""
import io, requests, pandas as pd
H = {"User-Agent": "Mozilla/5.0 research-script"}
g = lambda p: requests.get("https://en.wikipedia.org/wiki/" + p, headers=H, timeout=30).text
cur = pd.read_html(io.StringIO(g("List_of_S%26P_500_companies")), match="Symbol")[0]
ch = pd.read_html(io.StringIO(g("Historical_components_of_the_S%26P_500")))[0]
ch.columns = ["date", "add_ticker", "add_name", "rem_ticker", "rem_name", "reason", "refs"]
ch["date"] = pd.to_datetime(ch["date"], errors="coerce")
ch = ch[ch["date"] >= "2015-01-01"]
now = set(cur["Symbol"])
rm = ch["rem_ticker"].dropna().astype(str).str.strip()
rows = [(s, "current") for s in cur["Symbol"]] + [(s, "removed_since_2015") for s in rm if s not in now]
u = pd.DataFrame(rows, columns=["ticker", "status"]).drop_duplicates("ticker")
u["yahoo"] = u["ticker"].str.replace(".", "-", regex=False)
u.to_csv("data_us_sp500/universe.csv", index=False)
ch.to_csv("data_us_sp500/sp500_changes_since_2015.csv", index=False)
print(u.status.value_counts().to_dict(), "changes", len(ch))
