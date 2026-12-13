"""Client tối giản cho API công khai của Vietcap (VCI) — cùng nguồn mà vnstock dùng với source="VCI".

Không dùng thư viện vnstock: PyPI để `vnstock` ở trạng thái quarantined và thế hệ 6 cần khoá Open API
của nguồn (xem data/2015-2026-11/README.md). Gọi thẳng endpoint công khai của VCI.
Chỉ trả về dữ liệu thật từ API; không nội suy/điền giá trị.
"""
import time

import pandas as pd
import requests

BASE = "https://trading.vietcap.com.vn/api"
OHLC_URL = f"{BASE}/chart/OHLCChart/gap-chart"
LISTING_URL = f"{BASE}/price/symbols/getAll"
HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9,vi-VN;q=0.8,vi;q=0.7",
    "Content-Type": "application/json",
    "Referer": "https://trading.vietcap.com.vn/",
    "Origin": "https://trading.vietcap.com.vn",
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"),
}
TZ = "Asia/Ho_Chi_Minh"

_session = requests.Session()
_session.headers.update(HEADERS)


class ApiError(RuntimeError):
    pass


def request(method, url, retries=5, backoff=2.0, **kw):
    """Gọi API với retry + exponential backoff (cả khi 429/5xx)."""
    last = None
    for i in range(retries):
        try:
            r = _session.request(method, url, timeout=30, **kw)
            if r.status_code == 429 or r.status_code >= 500:
                last = ApiError(f"HTTP {r.status_code}: {r.text[:200]}")
            elif r.status_code != 200:
                raise ApiError(f"HTTP {r.status_code}: {r.text[:200]}")
            else:
                return r.json()
        except (requests.RequestException, ValueError) as e:
            last = e
        time.sleep(backoff * 2 ** i)
    raise ApiError(f"{type(last).__name__}: {last}")


def listing():
    """Danh sách mọi mã trên VCI (raw JSON list)."""
    return request("GET", LISTING_URL)


def history(symbol, start="1990-01-01", end="2026-11-07", count_back=7000):
    """OHLCV ngày. Trả về DataFrame date,open,high,low,close,volume (có thể rỗng)."""
    to_ts = int(pd.Timestamp(end, tz=TZ).normalize().timestamp()) + 86400
    payload = {"timeFrame": "ONE_DAY", "symbols": [symbol], "to": to_ts, "countBack": count_back}
    js = request("POST", OHLC_URL, json=payload)
    item = js[0] if isinstance(js, list) and js else js
    if not item or not isinstance(item, dict) or not item.get("t"):
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])
    d = pd.DataFrame({"t": item["t"], "open": item["o"], "high": item["h"],
                      "low": item["l"], "close": item["c"], "volume": item["v"]})
    d["date"] = (pd.to_datetime(pd.to_numeric(d["t"]), unit="s", utc=True)
                 .dt.tz_convert(TZ).dt.strftime("%Y-%m-%d"))
    d = d[(d["date"] >= start) & (d["date"] <= end)]
    return d[["date", "open", "high", "low", "close", "volume"]]
