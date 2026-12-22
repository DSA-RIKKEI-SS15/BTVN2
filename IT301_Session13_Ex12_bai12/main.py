"""Chương trình menu dòng lệnh kiểm tra tài khoản cảnh báo VietinBank. Chạy: python main.py"""
from danh_sach_den import make_blacklist, build_index, check_transfer, add_to_blacklist, screen_batch, bench

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETINBANK - CẢNH BÁO TÀI KHOẢN =====")
    print("1. Kiểm tra giao dịch")
    print("2. Thêm tài khoản cảnh báo")
    print("3. Kiểm tra một lô tài khoản")
    print("4. Đo tra cứu list và set")
    print("5. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    blacklist_index = build_index(make_blacklist())

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            account_text = input("Tài khoản nhận: ")
            amount_text = input("Số tiền: ")
            try:
                result = check_transfer(blacklist_index, account_text, amount_text)
                print(result)
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "2":
            account_text = input("Tài khoản cảnh báo: ")
            try:
                normalized = add_to_blacklist(blacklist_index, account_text)
                print(f"Đã thêm {normalized}. Danh sách có {len(blacklist_index)} tài khoản.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            batch_text = input("Các số tài khoản (cách nhau dấu phẩy): ")
            try:
                blocked_count, total_count, blocked_list = screen_batch(blacklist_index, batch_text)
                if blocked_list:
                    print(f"Chặn {blocked_count}/{total_count}: {', '.join(blocked_list)}")
                else:
                    print(f"Chặn {blocked_count}/{total_count}: không có")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            print("n | list (ms) | set (ms)")
            for n, list_ms, set_ms in bench(SIZES):
                print(f"{n} | {list_ms:.1f} | {set_ms:.2f}")

        elif choice == "5":
            print("Đã đóng công cụ kiểm tra. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
