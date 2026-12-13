# S&P 500 OHLCV 2015-01-02 → 2026-12-11 (Yahoo Finance, yfinance)

Bảng ngày × mã: open.csv, high.csv, low.csv, close.csv (chưa điều chỉnh cổ tức, đã theo chia tách theo Yahoo), adj_close.csv (điều chỉnh cổ tức + chia tách), volume.csv. `raw/` (từng mã) không commit.
`universe.csv`: 503 mã hiện tại + 249 mã bị loại khỏi S&P 500 từ 2015 (bảng thay đổi ở Wikipedia "Historical components of the S&P 500"). `missing_tickers.csv`: mã không lấy được.

## Độ phủ
- Mã hiện tại: 503/503 có dữ liệu.
- Mã đã bị loại từ 2015: **120/249 có dữ liệu**, 129 không có (Yahoo xóa phần lớn mã bị thâu tóm/phá sản/đổi mã). **Vẫn lệch sống sót**, không đủ để tuyên bố không survivorship bias.
- Lịch sử mỗi mã bắt đầu muộn hơn 2015-01-10 ở 85 mã (niêm yết muộn). 6 mã có dữ liệu dừng trước 2026-12-01.
- Chưa có thông tin: lợi suất hủy niêm yết, mã nào thuộc S&P 500 ở từng ngày (chỉ có danh sách thay đổi, không dựng thành mặt nạ thành viên), mã đổi ký hiệu (mã cũ có thể bị Yahoo gán cho công ty khác — chưa kiểm).
- Chưa kiểm: khớp giá với nguồn khác, ngày thiếu trong từng mã. Đầy đủ thì cần CRSP/Sharadar/Norgate.
