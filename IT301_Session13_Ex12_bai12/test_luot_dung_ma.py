import time
from luot_dung_ma import PromoTracker, normalize


def test_basic_scenario():
    tracker = PromoTracker()
    assert tracker.add_code("  xanh50 ", 2) == "Đã thêm mã XANH50 (2 lượt)"
    assert tracker.add_code("XANH50", 5) == "Mã đã tồn tại: XANH50"
    assert tracker.add_code("SALE", 0) == "Số lượt không hợp lệ: 0"
    assert tracker.use(" kh001 ", "xanh50") == "Áp dụng XANH50 cho KH001 (còn 1 lượt)"
    assert tracker.use("KH001", "XANH50") == "KH001 đã dùng mã XANH50"
    assert tracker.use("KH002", "XANH50") == "Áp dụng XANH50 cho KH002 (còn 0 lượt)"
    assert tracker.use("KH003", "XANH50") == "Mã XANH50 đã hết lượt"
    assert tracker.use("KH001", "TET2026") == "Mã không tồn tại: TET2026"
    assert tracker.remaining("xanh50") == 0
    assert tracker.remaining("TET2026") == -1


def test_trap1_one_customer_one_code_once():
    tracker = PromoTracker()
    tracker.add_code("XANH50", 3)
    tracker.add_code("XANH20", 2)

    assert tracker.use("KH001", "XANH50") == "Áp dụng XANH50 cho KH001 (còn 2 lượt)"
    # Dùng lại cùng mã bị từ chối và không trừ lượt
    assert tracker.use("KH001", "XANH50") == "KH001 đã dùng mã XANH50"
    assert tracker.remaining("XANH50") == 2
    # Cùng khách dùng mã khác vẫn thành công
    assert tracker.use("KH001", "XANH20") == "Áp dụng XANH20 cho KH001 (còn 1 lượt)"
    assert tracker.remaining("XANH20") == 1


def test_trap2_out_of_uses_and_check_order():
    tracker = PromoTracker()
    tracker.add_code("VIP1", 1)
    assert tracker.use("KH001", "VIP1") == "Áp dụng VIP1 cho KH001 (còn 0 lượt)"
    # Khách khác dùng khi đã hết lượt
    assert tracker.use("KH002", "VIP1") == "Mã VIP1 đã hết lượt"
    # Số lượt không bao giờ âm
    assert tracker.remaining("VIP1") == 0
    # Khách đã dùng mã này thử dùng lại khi mã đã hết lượt -> ưu tiên báo "đã dùng"
    assert tracker.use("KH001", "VIP1") == "KH001 đã dùng mã VIP1"


def test_trap3_case_and_whitespace_normalization():
    tracker = PromoTracker()
    assert normalize("  xanh50  ") == "XANH50"
    assert tracker.add_code("  xanh50  ", 2) == "Đã thêm mã XANH50 (2 lượt)"
    assert tracker.use("  kh001 ", " XaNh50") == "Áp dụng XANH50 cho KH001 (còn 1 lượt)"
    assert tracker.use("KH001", "xanh50 ") == "KH001 đã dùng mã XANH50"
    assert tracker.remaining("  Xanh50") == 1


def test_trap4_invalid_add_code():
    tracker = PromoTracker()
    assert tracker.add_code("TET", 0) == "Số lượt không hợp lệ: 0"
    assert tracker.add_code("TET", -5) == "Số lượt không hợp lệ: -5"
    assert tracker.remaining("TET") == -1

    assert tracker.add_code("TET", 3) == "Đã thêm mã TET (3 lượt)"
    assert tracker.add_code("  tet ", 10) == "Mã đã tồn tại: TET"
    # Không bị ghi đè số lượt
    assert tracker.remaining("TET") == 3


def test_trap5_tet_performance_100k():
    tracker = PromoTracker()
    tracker.add_code("TET60K", 60_000)

    start = time.perf_counter()
    success_count = 0
    # 100.000 yêu cầu của 80.000 khách (20.000 yêu cầu đầu bị lặp lại khách)
    for i in range(100_000):
        customer = f"KH{i % 80_000:05d}"
        msg = tracker.use(customer, "TET60K")
        if msg.startswith("Áp dụng"):
            success_count += 1
    elapsed = time.perf_counter() - start

    assert success_count == 60_000
    assert tracker.remaining("TET60K") == 0
    assert elapsed < 2.0, f"Quá chậm: {elapsed:.3f}s"
