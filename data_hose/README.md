# data_hose – HOSE 2015-01-05 → nay, không survivorship bias

Gồm cả mã đã hủy niêm yết/chuyển sàn, chỉ giữ giai đoạn mã giao dịch trên HOSE (xem `security_master.csv`).
Hàng = ngày, cột = mã. Ngày không giao dịch/đình chỉ = trống (NaN), không nội suy.

| File | Nội dung | Nguồn |
|---|---|---|
| prices.csv | giá đóng cửa ĐÃ điều chỉnh (đồng) | vnstock 5.2.2, VCI |
| volumes.csv | khối lượng khớp lệnh | vnstock, VCI |
| values.csv | **xấp xỉ** giá trị GD = prices × volumes (quyết định (a), 10/11/2026) | tính từ 2 file trên |
| security_master.csv | mỗi dòng = 1 giai đoạn niêm yết trên HOSE: ngày niêm yết/hủy, sàn trước/sau, lý do, nguồn | HSX + Vietstock + VCI |
| missing_tickers.csv | mã trong master không lấy được giá điều chỉnh | |
| QA.md | báo cáo kiểm tra chất lượng | |
| ENV.json | nguồn, thời điểm cào, phiên bản thư viện | |

Code: repo `ew-rie-hose`, thư mục `scrape/`.

## Bổ sung OHLCV (13/12/2026)

Cào lại ngày × mã từ API công khai Vietcap (VCI, cùng nguồn vnstock `source="VCI"`, không dùng thư viện vnstock vì PyPI cách ly) cho đúng 493 mã trong prices.csv, 2015-01-05 → 2026-11-10. Code: `scrape/scrape_ohlcv.py` (cào, resume theo mã, cache `ohlcv_raw/`), `scrape/build_panels.py` (ghép + kiểm), `scrape/vci_client.py`. Các file cũ giữ nguyên.

| File | Nội dung |
|---|---|
| opens.csv, highs.csv, lows.csv | open/high/low, cùng đơn vị đồng với prices.csv, điều chỉnh theo VCI tại thời điểm cào (13/12) |
| closes_vci.csv, volumes_vci.csv | close và volume mới từ VCI (để đối chiếu) |
| OHLCV_QA.txt | số đo kiểm tra tự động |

**Độ phủ:** 493/493 mã có dữ liệu. VCI còn có thêm 222.148 ô ngoài các ô của prices.csv (phiên mã chưa/không ở HOSE, ví dụ thời kỳ HNX/UPCoM); các ô này KHÔNG thuộc giai đoạn HOSE, khi dùng phải che bằng mặt nạ của prices.csv. Mọi ô có trong prices.csv đều có trong VCI (0 ô thiếu).

**Kiểm close:** cùng đơn vị (tỉ số prices/close_vci có trung vị 1,0000). 455/493 mã khớp gần như tuyệt đối (sai ≤ làm tròn). 34 mã lệch một **hệ số hằng trên toàn bộ lịch sử**, kể cả phiên cuối: AFX, AST, BID, BMC, BMI, BMP, BVH, DBT, DMX, DPR, DRL, DVV, FPT, GDT, HPA, LBM, MCM, MSB, MSH, PDN, PPC, S4A, SFC, SIP, SJD, SJS, SMB, TBC, TMP, TV2, VHC, VNM, VPX, VSH (hệ số prices/VCI từ 1,01 đến 2,08; BID 1,18). Đây là dấu hiệu VCI điều chỉnh thêm cổ tức/cổ phiếu thưởng xảy ra sau 10/11, hoặc VCI sửa lại hệ số. Chưa kiểm từng sự kiện. Vì open/high/low cùng hệ điều chỉnh với closes_vci, cho 34 mã này nên dùng tỉ số trong phiên (O/C, C/O) hoặc nhân hệ số, không trộn trực tiếp với prices.csv.

**Kiểm volume:** volumes.csv và volumes_vci.csv giống nhau 100% cho 2015–2024 và khác chỉ ở 48 mã trong 2025–2026 (volume mới nhỏ hơn hoặc bằng, tỉ số tối thiểu 0,556). Kết luận: volume VCI CÓ điều chỉnh theo sự kiện và phần lớn lịch sử cũ trùng; chênh ở 2025–2026 do VCI điều chỉnh lại sau lần cào 10/11. Cần xem lại nếu dùng volume sát ngày chia tách.

**Kiểm OHLC:** 4.576 ô (161 mã, chủ yếu 2018–2022) vi phạm low ≤ min(open, close) hoặc max(open, close) ≤ high, độ lệch trung vị 5,7% giá; 2 ô open = 0. Đây là lỗi nguồn VCI, giữ nguyên không sửa; cần lọc khi dùng.

**Chưa có:** giá trị khớp lệnh thật (value). API chart của VCI không trả value; values.csv vẫn là xấp xỉ giá × volume. Nếu cần value thật phải dùng nguồn khác (ví dụ API VCI/HSX cấp key).
