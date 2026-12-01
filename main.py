"""Chương trình menu dòng lệnh nhật ký quẹt thẻ Viettel Tower. Chạy: python main.py"""
from quet_the import make_logs, to_text, latest, add_swipe, count_card, busiest_hour, benchmark

SIZES = (20000, 40000, 80000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL TOWER - NHẬT KÝ QUẸT THẺ =====")
    print("1. Xem các lượt quẹt gần nhất")
    print("2. Ghi lượt quẹt mới")
    print("3. Tra cứu")
    print("4. Đo hiệu năng")
    print("5. Thoát")


def latest_menu(logs):
    """Chức năng 1: hỏi số lượt k (số nguyên dương), in k lượt gần nhất "<i>. <HH:MM> | <mã thẻ>"."""
    k_text = input("Số lượt cần xem: ").strip()
    if not k_text.isdigit() or int(k_text) == 0:
        print("Lỗi: Số lượt phải là số nguyên dương")
        return
    k = int(k_text)
    recent_logs = latest(logs, k)
    if not recent_logs:
        print("Chưa có lượt quẹt nào.")
        return
    for idx, entry in enumerate(recent_logs, start=1):
        print(f"{idx}. {to_text(entry[1])} | {entry[0]}")


def add_menu(logs):
    """Chức năng 2: hỏi mã thẻ, giờ quẹt; in kết quả hoặc "Lỗi: <thông báo>"."""
    card = input("Mã thẻ: ")
    time_text = input("Giờ quẹt (HH:MM): ")
    try:
        entry = add_swipe(logs, card, time_text)
        print(f"Đã ghi lượt {entry[0]} lúc {to_text(entry[1])}. Tổng {len(logs)} lượt.")
    except ValueError as err:
        print(f"Lỗi: {err}")


def search_menu(logs):
    """Chức năng 3, menu phụ: 1 số lượt của một thẻ, 2 giờ đông nhất."""
    print("1. Số lượt của một thẻ  2. Giờ đông nhất")
    choice = input("Chọn tra cứu: ").strip()
    if choice == "1":
        card = input("Mã thẻ: ").strip().upper()
        cnt = count_card(logs, card)
        print(f"Thẻ {card} quẹt {cnt} lượt.")
    elif choice == "2":
        hour, cnt = busiest_hour(logs)
        if hour is None:
            print("Chưa có lượt quẹt nào.")
        else:
            print(f"Giờ đông nhất: {hour:02d}:00-{hour:02d}:59 với {cnt} lượt.")
    else:
        print("Lựa chọn không hợp lệ.")


def benchmark_menu():
    """Chức năng 4: in bảng thời gian của hai thao tác với n = 20.000, 40.000, 80.000 và tỉ lệ so với n trước đó."""
    rows = benchmark(SIZES)
    print("n | đếm lượt một thẻ (ms) | giờ đông nhất (ms)")
    prev_ms1, prev_ms2 = None, None
    for n, ms1, ms2 in rows:
        if prev_ms1 is None:
            print(f"{n} | {ms1:.2f} | {ms2:.2f}")
        else:
            r1 = ms1 / prev_ms1 if prev_ms1 > 0 else 0
            r2 = ms2 / prev_ms2 if prev_ms2 > 0 else 0
            print(f"{n} | {ms1:.2f} (x{r1:.1f}) | {ms2:.2f} (x{r2:.1f})")
        prev_ms1, prev_ms2 = ms1, ms2


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lựa chọn sai in thông báo và hỏi lại."""
    logs = make_logs()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            latest_menu(logs)
        elif choice == "2":
            add_menu(logs)
        elif choice == "3":
            search_menu(logs)
        elif choice == "4":
            benchmark_menu()
        elif choice == "5":
            print("Đã lưu nhật ký. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
