# Phân tích và thiết kế giải pháp — Bài 12: Quản lý lượt dùng mã khuyến mãi Xanh SM

## 1. Phân tích Input / Output

| Hàm / Phương thức | Đầu vào (Input) | Đầu ra (Output) — Trường hợp thường | Đầu ra (Output) — Các bẫy dữ liệu |
|---|---|---|---|
| `normalize(text)` *(có sẵn)* | `text: str` | `str`: chuỗi đã bỏ khoảng trắng hai đầu và viết hoa (VD: `"  xanh50 "` → `"XANH50"`). | **Bẫy 3:** Mọi biến thể chữ thường / có khoảng trắng như `" kh001 "`, `"XaNh50"` đều quy về cùng dạng chuẩn `"KH001"`, `"XANH50"`. |
| `add_code(code, max_uses)` | `code: str`, `max_uses: int` | `str`: `"Đã thêm mã <CODE> (<max_uses> lượt)"` và lưu mã vào hệ thống. | **Bẫy 3 & Bẫy 4:**<br>- Mã đã tồn tại (kể cả viết khác kiểu): `"Mã đã tồn tại: <CODE>"` (không ghi đè số lượt).<br>- `max_uses < 1` (0 hoặc số âm): `"Số lượt không hợp lệ: <max_uses>"` (không thêm mã). |
| `use(customer, code)` | `customer: str`, `code: str` | `str`: `"Áp dụng <CODE> cho <CUSTOMER> (còn <k> lượt)"`, đồng thời trừ 1 lượt và ghi nhận `(customer, code)`. | - Mã chưa có: `"Mã không tồn tại: <CODE>"`.<br>- **Bẫy 1 & 3:** Khách đã dùng mã này (kể cả viết khác kiểu): `"<CUSTOMER> đã dùng mã <CODE>"` (không trừ lượt; dùng mã khác vẫn được).<br>- **Bẫy 2:** Mã hết lượt (`remaining == 0`): `"Mã <CODE> đã hết lượt"` (số lượt không bao giờ âm).<br>- Mọi trường hợp từ chối đều không làm thay đổi dữ liệu. |
| `remaining(code)` | `code: str` | `int`: số lượt còn lại ($\ge 0$) của mã sau khi chuẩn hóa. | - Mã không tồn tại: trả về `-1`.<br>- **Bẫy 3:** `remaining("xanh50")` và `remaining(" XANH50 ")` trả cùng một giá trị. |

---

## 2. Thiết kế giải pháp

Để cả hai truy vấn **"mã còn mấy lượt?"** và **"khách đã dùng mã này chưa?"** đều chạy trong thời gian trung bình **$O(1)$** (đáp ứng 100.000 yêu cầu đợt Tết trong dưới 2 giây mà không dùng `collections`), ta sử dụng hai cấu trúc dữ liệu dựa trên bảng băm (hash table) có sẵn của Python:

1. **`self._remaining: dict[str, int]`**
   - Ánh xạ `mã_đã_chuẩn_hóa -> số_lượt_còn_lại`.
   - Kiểm tra mã tồn tại (`code in self._remaining`), đọc lượt (`self._remaining.get(code, -1)`), và giảm lượt (`self._remaining[code] -= 1`) đều tốn **$O(1)$ trung bình**.

2. **`self._used: set[tuple[str, str]]`**
   - Lưu tập hợp các cặp `(khách_đã_chuẩn_hóa, mã_đã_chuẩn_hóa)` đã áp dụng thành công.
   - Kiểm tra `(customer, code) in self._used` và thêm mới `self._used.add((customer, code))` đều tốn **$O(1)$ trung bình**.
   - Một khách dùng mã khác tạo ra cặp `(customer, other_code)` khác nên vẫn được phép áp dụng (đúng Bẫy 1).

**Vì sao cặp `(khách, mã)` phải là `tuple`?**
- `set` trong Python hoạt động dựa trên **giá trị băm (`hash`)** của từng phần tử, vì vậy phần tử đưa vào `set` bắt buộc phải **bất biến (immutable) và băm được (hashable)**.
- `tuple` gồm các phần tử `str` là kiểu bất biến nên có giá trị `hash` cố định trong suốt vòng đời, có thể lưu trực tiếp trong `set`.
- Ngược lại, `list` (`[customer, code]`) là kiểu khả biến (mutable) nên không băm được (`TypeError: unhashable type: 'list'`).

---

## 3. Chạy tay các lệnh `use` trong kịch bản

Trạng thái ban đầu sau các lệnh `add_code` của kịch bản (`add_code("  xanh50 ", 2)` thành công, `add_code("XANH50", 5)` và `add_code("SALE", 0)` bị từ chối):
- `_remaining = {'XANH50': 2}`
- `_used = set()`

| Bước | Lệnh `use` | Thông báo trả về | `_remaining` sau lệnh | `_used` sau lệnh |
|---|---|---|---|---|
| 1 | `use(" kh001 ", "xanh50")` | `Áp dụng XANH50 cho KH001 (còn 1 lượt)` | `{'XANH50': 1}` | `{('KH001', 'XANH50')}` |
| 2 | `use("KH001", "XANH50")` | `KH001 đã dùng mã XANH50` | `{'XANH50': 1}` | `{('KH001', 'XANH50')}` |
| 3 | `use("KH002", "XANH50")` | `Áp dụng XANH50 cho KH002 (còn 0 lượt)` | `{'XANH50': 0}` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |
| 4 | `use("KH003", "XANH50")` | `Mã XANH50 đã hết lượt` | `{'XANH50': 0}` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |
| 5 | `use("KH001", "TET2026")` | `Mã không tồn tại: TET2026` | `{'XANH50': 0}` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |
| *(6 - mở rộng)* | `use("KH001", "XANH50")` *(khi mã đã hết lượt)* | `KH001 đã dùng mã XANH50` | `{'XANH50': 0}` | `{('KH001', 'XANH50'), ('KH002', 'XANH50')}` |

*(Lưu ý: ở các bước bị từ chối như bước 2, 4, 5, 6, cả `_remaining` lẫn `_used` đều giữ nguyên không đổi.)*

---

## 4. Ảnh hưởng của thứ tự kiểm tra trong `use`

Một yêu cầu có thể vi phạm **nhiều điều kiện cùng lúc**, nên thứ tự kiểm tra quyết định lý do từ chối nào được ghi nhận trên màn hình thống kê của nhóm khuyến mãi.

**Ví dụ cụ thể khi đổi thứ tự kiểm tra "đã dùng" và "hết lượt":**
- Giả sử mã `XANH50` có 2 lượt; `KH001` và `KH002` đã dùng hết cả 2 lượt → hiện tại `_remaining['XANH50'] == 0` và `('KH001', 'XANH50') in _used`.
- Lúc này, `KH001` tiếp tục gửi yêu cầu `use("KH001", "XANH50")`:
  - **Đúng đặc tả (kiểm tra "đã dùng" trước "hết lượt"):** trả về `"KH001 đã dùng mã XANH50"` (phản ánh đúng lỗi từ phía khách dùng lại mã, kể cả khi mã vừa hết lượt).
  - **Nếu đảo ngược (kiểm tra "hết lượt" trước "đã dùng"):** trả về `"Mã XANH50 đã hết lượt"`, làm sai lệch thống kê số lượt từ chối theo lý do giữa "dùng lại" và "hết lượt".

---

## 5. Ước lượng số phép so sánh nếu dùng `list` cho mỗi mã (100.000 yêu cầu)

Giả sử lưu danh sách khách đã dùng mã `TET60K` bằng một `list` và kiểm tra bằng `customer in used_list` (tìm kiếm tuyến tính $O(m)$ với $m$ là số khách đã dùng):

- **60.000 yêu cầu áp dụng thành công** (60.000 khách khác nhau):
  - Khách thứ 1 so sánh $0$ lần, khách thứ 2 so sánh $1$ lần, ..., khách thứ 60.000 so sánh $59.999$ lần (vì chưa có trong list nên phải duyệt tới cuối).
  - Tổng số phép so sánh cho 60.000 lần thành công:
    $$\sum_{i=0}^{59999} i = rac{60000 	imes 59999}{2} pprox 1{,}8 	imes 10^9 	ext{ (1,8 tỷ phép so sánh)}$$
- **40.000 yêu cầu còn lại** (khi danh sách đã có tới 60.000 phần tử):
  - Nếu yêu cầu bị từ chối do hết lượt nhưng vẫn kiểm tra "đã dùng" trước trên khách mới: mỗi yêu cầu duyệt hết 60.000 phần tử → thêm tối đa $40000 	imes 60000 = 2{,}4 	imes 10^9$ phép so sánh (hoặc khoảng $1{,}2 	imes 10^9$ nếu là khách trùng phân bố đều).
- **Tổng cộng:** khoảng **3 tỷ đến 4,2 tỷ phép so sánh** — chạy trên Python sẽ mất hàng chục giây đến vài phút, vượt xa ngưỡng 2 giây của Bẫy 5. Dùng `set` giảm tổng số bước xuống chỉ còn $O(100000)$, thực tế chạy hết **~0,40 giây**.

---

## 6. Kịch bản riêng và đối chiếu dự đoán với kết quả chạy thật

**Kịch bản:** Mã `GIAM30` có 2 lượt; ba khách `KH10`, `KH20`, `KH30` cùng áp mã, xen kẽ `KH10` cố dùng lại mã của mình (cả viết thường lẫn lúc mã đã hết lượt).

| Bước | Lệnh gọi | Dự đoán trước khi chạy | Kết quả chạy thật | Khớp? |
|---|---|---|---|---|
| 1 | `add_code("GIAM30", 2)` | `Đã thêm mã GIAM30 (2 lượt)` | `Đã thêm mã GIAM30 (2 lượt)` | Khớp |
| 2 | `use("KH10", "GIAM30")` | `Áp dụng GIAM30 cho KH10 (còn 1 lượt)` | `Áp dụng GIAM30 cho KH10 (còn 1 lượt)` | Khớp |
| 3 | `use("kh10", "giam30")` | `KH10 đã dùng mã GIAM30` | `KH10 đã dùng mã GIAM30` | Khớp |
| 4 | `use("KH20", "GIAM30")` | `Áp dụng GIAM30 cho KH20 (còn 0 lượt)` | `Áp dụng GIAM30 cho KH20 (còn 0 lượt)` | Khớp |
| 5 | `use("KH10", "GIAM30")` | `KH10 đã dùng mã GIAM30` | `KH10 đã dùng mã GIAM30` | Khớp |
| 6 | `use("KH30", "GIAM30")` | `Mã GIAM30 đã hết lượt` | `Mã GIAM30 đã hết lượt` | Khớp |

---

## 7. Bộ dữ liệu thử (phủ đủ 5 bẫy)

| # | Bẫy kiểm tra | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|---|---|
| 1 | **Bẫy 1** (Một khách, một mã, một lần; dùng mã khác vẫn được) | Thêm `XANH50` (3), `XANH20` (2). `KH001` dùng `XANH50` 2 lần, rồi dùng `XANH20`. | Lần 1: thành công (còn 2); Lần 2: `KH001 đã dùng mã XANH50` (vẫn còn 2); `XANH20`: thành công (còn 1). | PASS (`test_trap1_one_customer_one_code_once`) |
| 2 | **Bẫy 2** (Hết lượt & không âm & thứ tự kiểm tra) | Thêm `VIP1` (1). `KH001` dùng `VIP1`, rồi `KH002` dùng `VIP1`, rồi `KH001` dùng lại `VIP1`. | `KH001` lần 1: còn 0; `KH002`: `Mã VIP1 đã hết lượt`; `remaining == 0`; `KH001` lần 2: `KH001 đã dùng mã VIP1`. | PASS (`test_trap2_out_of_uses_and_check_order`) |
| 3 | **Bẫy 3** (Viết khác kiểu & khoảng trắng) | `add_code("  xanh50  ", 2)`, `use("  kh001 ", " XaNh50")`, `use("KH001", "xanh50 ")`, `remaining("  Xanh50")` | Lần 1: thành công (còn 1); Lần 2: `KH001 đã dùng mã XANH50`; `remaining == 1`. | PASS (`test_trap3_case_and_whitespace_normalization`) |
| 4 | **Bẫy 4** (Thêm mã sai: lượt $\le 0$ hoặc trùng mã) | `add_code("TET", 0)`, `add_code("TET", -5)`, `add_code("TET", 3)`, `add_code("  tet ", 10)` | Báo `Số lượt không hợp lệ: 0`, `Số lượt không hợp lệ: -5`, thêm thành công (3 lượt), báo `Mã đã tồn tại: TET`, `remaining("TET") == 3`. | PASS (`test_trap4_invalid_add_code`) |
| 5 | **Bẫy 5** (Đợt Tết — hiệu năng 100.000 yêu cầu) | Thêm `TET60K` (60.000 lượt); gửi 100.000 lệnh `use` từ 80.000 khách. | Đúng 60.000 lần áp dụng thành công, `remaining == 0`, thời gian chạy `< 2s`. | PASS (`test_trap5_tet_performance_100k`: 60.000 lần thành công, **~0,40s**) |
| 6 | **Kịch bản chuẩn & mã không tồn tại** | Chạy kịch bản đầy đủ mục 3 (`XANH50` 2 lượt, `TET2026` không tồn tại). | In khớp 100% 9 dòng đầu ra chuẩn; `remaining("TET2026") == -1`. | PASS (`test_basic_scenario` & `python luot_dung_ma.py`) |

---

## 8. Phân tích độ phức tạp (Big-O)

Gọi $M$ là số mã khuyến mãi đã thêm, $U$ là tổng số lần áp dụng thành công, và $L$ là độ dài chuỗi mã / mã khách (thường rất nhỏ, xem như hằng số $O(1)$).

| Hàm / Phương thức | Thời gian (Trung bình) | Bộ nhớ phụ thêm (mỗi lần gọi) | Lý do |
|---|---|---|---|
| `normalize(text)` | $O(L)$ (coi là $O(1)$ với mã ngắn) | $O(L)$ | Duyệt chuỗi để cắt khoảng trắng và chuyển chữ hoa, tạo chuỗi mới. |
| `add_code(code, max_uses)` | $O(1)$ trung bình | $O(1)$ (tăng `_remaining` thêm 1 mục khi thành công) | Tra cứu và chèn vào bảng băm `dict` tốn $O(1)$ trung bình. |
| `use(customer, code)` | $O(1)$ trung bình | $O(1)$ (tăng `_used` thêm 1 tuple khi thành công) | Tra cứu `dict`, kiểm tra `tuple` trong `set`, giảm giá trị trong `dict`, thêm `tuple` vào `set` đều tốn $O(1)$ trung bình. |
| `remaining(code)` | $O(1)$ trung bình | $O(1)$ | Tra cứu trực tiếp qua `dict.get()` tốn $O(1)$ trung bình. |
| **Tổng bộ nhớ của đối tượng** | — | **$O(M + U)$** | `_remaining` lưu $M$ cặp `(code, count)`; `_used` lưu $U$ cặp `(customer, code)` đã dùng thành công. Với $Q$ yêu cầu tổng cộng, tổng thời gian chạy là **$O(Q)$** trung bình. |
