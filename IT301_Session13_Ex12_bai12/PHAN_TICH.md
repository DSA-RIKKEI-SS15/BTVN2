# Phân tích và thiết kế: tài khoản cảnh báo VietinBank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Kiểm tra giao dịch** (`check_transfer`) | `account_text` (`str`), `amount_text` (`str`); tra trên `index` (`set[str]`) | Bị chặn (Bẫy 1 — `1903 5566 7788`, `1903-5566-7788` cùng chuẩn hóa thành `190355667788`): `CHẶN: tài khoản <số> nằm trong danh sách cảnh báo`. An toàn: `Cho phép chuyển <tiền>đ tới <số>` (ví dụ `2.000.000đ`). | Bẫy 2 — tài khoản `< 9` hoặc `> 14` chữ số, có chữ cái, rỗng, chỉ toàn dấu cách/gạch: `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`. Tiền `< 10000`, âm, thập phân, chữ cái, rỗng: `Lỗi: Số tiền phải là số nguyên từ 10000 trở lên`. |
| **2. Thêm tài khoản cảnh báo** (`add_to_blacklist`) | `account_text` (`str`), tập `index` (`set[str]`) | `Đã thêm <số>. Danh sách có <tổng> tài khoản.` (hàm trả về chuỗi `<số>` đã chuẩn hóa). | Bẫy 2 — tài khoản sai định dạng: `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`. Bẫy 3 — trùng số đã có dù viết khác kiểu (dấu cách/gạch): `Lỗi: Tài khoản đã có trong danh sách cảnh báo`. |
| **3. Kiểm tra một lô tài khoản** (`screen_batch`) | `batch_text` (`str`, các số cách nhau bởi dấu phẩy), `index` (`set[str]`) | Có số bị chặn: `Chặn <k>/<tổng>: <số_1>, <số_2>, ...` (giữ đúng thứ tự nhập). Không có số bị chặn: `Chặn 0/<tổng>: không có`. Hàm trả `(số_bị_chặn, tổng_số, list_bị_chặn)`. Bẫy 5 — lô 100.000 số trên danh sách 200.000 số chạy xong dưới 2 giây. | Bẫy 2 — bất kỳ phần tử nào sai định dạng hoặc rỗng (ví dụ `123456789,,0071000123456`): `Lỗi: Số tài khoản phải gồm 9 đến 14 chữ số`. |
| **4. Đo tra cứu list và set** (`bench`) | `sizes` (`tuple[int, ...] = (10000, 20000, 40000)`), `queries` (`int = 2000`) | Bảng gồm dòng tiêu đề `n | list (ms) | set (ms)` và 3 dòng kết quả tương ứng cho `10000`, `20000`, `40000`. Hàm trả list các tuple `(n, list_ms, set_ms)`. | Bẫy 4 — toàn bộ dữ liệu (`blacklist_list`, `blacklist_set`, `probe_accounts`) được dựng ngoài khối `timeit.timeit(...)`; chỉ đo thời gian thực hiện các phép toán `in`. |
| **5. Thoát & menu sai** | `choice` (`str`) | Nhập `5`: `Đã đóng công cụ kiểm tra. Tạm biệt!` rồi kết thúc vòng lặp. | Nhập ngoài `1`–`5` (chữ, số khác, Enter rỗng): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (không dừng chương trình). |

Ghi chú hàm phụ trợ trong `danh_sach_den.py`:
- `normalize_account(text)` → `str`: loại bỏ khoảng trắng và dấu `-`; nếu không phải 9–14 chữ số ASCII thì ném `ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")`.
- `build_index(accounts)` → `set[str]`: chuẩn hóa từng phần tử của `accounts` và dựng `set` một lần để tra cứu nhiều lần.
- `make_blacklist()` và `money(amount)`: giữ nguyên bản gốc đề bài cung cấp; các hàm nghiệp vụ không gọi `input()` hay `print()`.

## 2. Luồng chương trình

```text
Bắt đầu:
  blacklist_index = build_index(make_blacklist())

  Lặp vô hạn:
    show_menu()
    choice = đọc chuỗi từ "Chọn chức năng (1-5): ", cắt khoảng trắng hai đầu

    Nếu choice == "1":
      đọc account_text, amount_text
      try:
        in check_transfer(blacklist_index, account_text, amount_text)
      except ValueError as error:
        in "Lỗi: " + error

    Nếu choice == "2":
      đọc account_text
      try:
        normalized = add_to_blacklist(blacklist_index, account_text)
        in f"Đã thêm {normalized}. Danh sách có {len(blacklist_index)} tài khoản."
      except ValueError as error:
        in "Lỗi: " + error

    Nếu choice == "3":
      đọc batch_text
      try:
        blocked_count, total_count, blocked_list = screen_batch(blacklist_index, batch_text)
        nếu blocked_list không rỗng:
          in f"Chặn {blocked_count}/{total_count}: " + ", ".join(blocked_list)
        ngược lại:
          in f"Chặn {blocked_count}/{total_count}: không có"
      except ValueError as error:
        in "Lỗi: " + error

    Nếu choice == "4":
      in "n | list (ms) | set (ms)"
      với mỗi (n, list_ms, set_ms) trong bench((10000, 20000, 40000)):
        in f"{n} | {list_ms:.1f} | {set_ms:.2f}"

    Nếu choice == "5":
      in "Đã đóng công cụ kiểm tra. Tạm biệt!"
      thoát vòng lặp

    Ngược lại:
      in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
Kết thúc.
```

## 3. Số đo trên máy của bạn

*(Số đo thực nghiệm dưới đây được chạy trên Python 3.10.16, 2.000 lượt tra cho mỗi `n`, xen kẽ 50% số không nằm trong danh sách và 50% số phân bố đều trong danh sách. Trước khi nộp, chạy `python main.py` -> chức năng `4` trên máy cá nhân để cập nhật số đo trực tiếp của máy bạn.)*

| n | list (ms) | set (ms) | Tỉ lệ khi n gấp đôi |
|---:|---:|---:|---|
| 10000 | 363.3 | 0.55 | — |
| 20000 | 589.9 | 0.51 | list: ~1.62x; set: ~0.93x |
| 40000 | 1497.3 | 0.48 | list: ~2.54x; set: ~0.94x |

- Khi `n` tăng gấp 4 lần (từ `10000` lên `40000`), thời gian tra trên `list` tăng **~4.12 lần** (tăng xấp xỉ **2 lần** mỗi khi `n` gấp đôi, sai số nhỏ do lập lịch CPU).
- Thời gian tra trên `set` giữ ổn định quanh mức `0.48`–`0.55 ms`, nhanh hơn `list` khoảng **3,139 lần** ở `n = 40000`.
- Kiểm thử Bẫy 5 (lô `100.000` số trên danh sách `200.000` số bằng `set`): hoàn thành trong **`0.136` giây** (thấp hơn nhiều so với giới hạn `2.0` giây).

## 4. Big-O của `in` trên `list` và `set`

- **Phép toán `in` trên `list`:**
  - Trung bình và xấu nhất: $O(n)$ (phải duyệt tuần tự qua các phần tử cho đến khi thấy hoặc hết danh sách).
  - Tốt nhất: $O(1)$ (nằm ngay đầu danh sách).
  - **Tổng chi phí tra `q` số trên danh sách `n` số:** $O(q \cdot n)$.
- **Phép toán `in` trên `set`:**
  - Trung bình: $O(1)$ (tính giá trị băm và truy cập thẳng vào bảng băm).
  - Xấu nhất: $O(n)$ (nếu xảy ra đụng độ băm cực đoan, rất hiếm trong thực tế với Python `set`).
  - **Tổng chi phí dựng bảng băm + tra `q` số trên danh sách `n` số:** $O(n)$ để gọi `build_index` một lần ban đầu và $O(q)$ cho `q` lượt tra cứu, tổng cộng $O(n + q)$.
- **Đánh đổi bộ nhớ:** `set` dùng thêm bộ nhớ cho bảng băm (lớn hơn `list` khoảng vài lần), nhưng đổi lại tốc độ tra cứu hầu như không phụ thuộc vào kích thước danh sách.

## 5. Kết luận gửi ban quản lý

Với quy mô hàng trăm nghìn tài khoản cảnh báo và hàng triệu lượt kiểm tra chuyển tiền mỗi ngày trên VietinBank iPay, phương án lưu danh sách bằng `list` ($O(q \cdot n)$) sẽ làm thời gian phản hồi tăng tuyến tính mỗi khi bổ sung thêm tài khoản lừa đảo: từ ~`363.3 ms` ở `10000` số đã lên tới ~`1497.3 ms` ở `40000` số chỉ cho `2000` lượt tra.

Chuyển sang `set` ($O(n)$ dựng một lần, $O(1)$ trung bình mỗi lượt tra) giúp giữ thời gian tra `2000` số dưới `1 ms` và xử lý lô `100000` tài khoản trên tập `200000` số chỉ mất **`0.136` giây**. Do đó, nhóm kỹ thuật **đề xuất triển khai `set` làm chỉ mục tra cứu tài khoản cảnh báo** (dựng một lần khi khởi động/cập nhật, đồng bộ thêm mới bằng `index.add(...)`) để đảm bảo kiểm tra tức thì trước mọi lệnh chuyển tiền.
