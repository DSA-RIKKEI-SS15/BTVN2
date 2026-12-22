"""Kiểm tra tài khoản nhận tiền với danh sách cảnh báo lừa đảo của VietinBank."""
import timeit


def make_blacklist():
    """Có sẵn. Danh sách tài khoản cảnh báo mẫu (có số viết kèm dấu cách, dấu gạch)."""
    return ["1903 5566 7788", "0071000123456", "108-869-123-456", "19035566778899", "123456789", "9704 1234 5678"]


def money(amount):
    """Có sẵn. Số tiền có dấu chấm ngăn cách hàng nghìn."""
    return f"{amount:,}".replace(",", ".")


def normalize_account(text):
    """Bỏ dấu cách, dấu gạch; hợp lệ khi gồm 9 đến 14 chữ số."""
    cleaned = text.strip().replace(" ", "").replace("-", "")
    if not (cleaned.isascii() and cleaned.isdigit() and 9 <= len(cleaned) <= 14):
        raise ValueError("Số tài khoản phải gồm 9 đến 14 chữ số")
    return cleaned


def build_index(accounts):
    """Set các số tài khoản đã chuẩn hóa (tạo một lần, tra nhiều lần)."""
    return {normalize_account(account) for account in accounts}


def check_transfer(index, account_text, amount_text):
    """Dòng kết quả kiểm tra một giao dịch."""
    account = normalize_account(account_text)

    # Kiểm tra số tiền: chỉ nhận chữ số ASCII nguyên không âm, từ 10.000 trở lên
    raw_amount = amount_text.strip()
    if not (raw_amount.isascii() and raw_amount.isdigit()):
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")

    amount = int(raw_amount)
    if amount < 10000:
        raise ValueError("Số tiền phải là số nguyên từ 10000 trở lên")

    if account in index:
        return f"CHẶN: tài khoản {account} nằm trong danh sách cảnh báo"
    return f"Cho phép chuyển {money(amount)}đ tới {account}"


def add_to_blacklist(index, account_text):
    """Thêm tài khoản cảnh báo; trả số đã chuẩn hóa."""
    account = normalize_account(account_text)
    if account in index:
        raise ValueError("Tài khoản đã có trong danh sách cảnh báo")
    index.add(account)
    return account


def screen_batch(index, batch_text):
    """Kiểm tra một lô số tài khoản cách nhau dấu phẩy; trả (số bị chặn, tổng số, list số bị chặn theo thứ tự)."""
    parts = batch_text.split(",")
    blocked_accounts = []
    for part in parts:
        account = normalize_account(part)
        if account in index:
            blocked_accounts.append(account)
    return len(blocked_accounts), len(parts), blocked_accounts


def bench(sizes, queries=2000):
    """Mỗi n: (n, ms tra queries lần bằng `in` trên list, ms tra bằng `in` trên set). Dữ liệu dựng ngoài phần tính giờ."""
    results = []
    for n in sizes:
        # Dựng dữ liệu và bộ truy vấn ngoài phần tính giờ
        blacklist_list = [str(100000000 + i) for i in range(n)]
        blacklist_set = set(blacklist_list)

        # Xen kẽ tài khoản không có trong danh sách (quét hết list) và tài khoản phân bố đều trong danh sách
        probe_accounts = [
            str(900000000 + i) if i % 2 == 0 else blacklist_list[(i * n // max(queries, 1)) % n]
            for i in range(queries)
        ]

        def lookup_list():
            for account in probe_accounts:
                _ = account in blacklist_list

        def lookup_set():
            for account in probe_accounts:
                _ = account in blacklist_set

        list_ms = timeit.timeit(lookup_list, number=1) * 1000
        set_ms = timeit.timeit(lookup_set, number=1) * 1000
        results.append((n, list_ms, set_ms))
    return results
