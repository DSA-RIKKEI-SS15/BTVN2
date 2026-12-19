def normalize(text):
    """Chuẩn hóa mã khuyến mãi / mã khách hàng: bỏ khoảng trắng hai đầu và viết hoa."""
    return text.strip().upper()


class PromoTracker:
    """Quản lý lượt dùng mã khuyến mãi và ngăn khách dùng lại mã."""

    def __init__(self):
        # dict ánh xạ code -> số lượt còn lại: tra cứu và cập nhật O(1) trung bình
        self._remaining = {}
        # set lưu các tuple (customer, code) đã áp dụng thành công: kiểm tra trùng O(1) trung bình
        self._used = set()

    def add_code(self, code, max_uses):
        normalized_code = normalize(code)
        # Kiểm tra mã đã tồn tại trong bảng băm: O(1) trung bình
        if normalized_code in self._remaining:
            return f"Mã đã tồn tại: {normalized_code}"
        if max_uses < 1:
            return f"Số lượt không hợp lệ: {max_uses}"
        self._remaining[normalized_code] = max_uses
        return f"Đã thêm mã {normalized_code} ({max_uses} lượt)"

    def use(self, customer, code):
        normalized_customer = normalize(customer)
        normalized_code = normalize(code)

        # Bước 1: kiểm tra mã có tồn tại không — O(1) trung bình nhờ dict
        if normalized_code not in self._remaining:
            return f"Mã không tồn tại: {normalized_code}"

        # Bước 2: kiểm tra khách đã dùng mã này chưa — O(1) trung bình nhờ set của tuple
        pair = (normalized_customer, normalized_code)
        if pair in self._used:
            return f"{normalized_customer} đã dùng mã {normalized_code}"

        # Bước 3: kiểm tra mã còn lượt không — O(1) trung bình
        if self._remaining[normalized_code] <= 0:
            return f"Mã {normalized_code} đã hết lượt"

        # Chỉ cập nhật đồng thời cả 2 cấu trúc khi mọi kiểm tra đều hợp lệ
        self._remaining[normalized_code] -= 1
        self._used.add(pair)
        return (
            f"Áp dụng {normalized_code} cho {normalized_customer} "
            f"(còn {self._remaining[normalized_code]} lượt)"
        )

    def remaining(self, code):
        normalized_code = normalize(code)
        # Tra cứu số lượt còn lại trong dict: O(1) trung bình
        return self._remaining.get(normalized_code, -1)


if __name__ == "__main__":
    tracker = PromoTracker()
    print(tracker.add_code("  xanh50 ", 2))
    print(tracker.add_code("XANH50", 5))
    print(tracker.add_code("SALE", 0))
    print(tracker.use(" kh001 ", "xanh50"))
    print(tracker.use("KH001", "XANH50"))
    print(tracker.use("KH002", "XANH50"))
    print(tracker.use("KH003", "XANH50"))
    print(tracker.use("KH001", "TET2026"))
    print("Còn lại:", tracker.remaining("xanh50"), tracker.remaining("TET2026"))
