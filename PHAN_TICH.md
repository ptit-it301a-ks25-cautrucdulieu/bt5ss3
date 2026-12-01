# Phân tích và thiết kế: Hệ thống nhật ký quẹt thẻ ra vào tòa nhà Viettel Tower

Sinh viên thực hiện: **Đỗ Hoàng Sơn**  
Mã sinh viên: **PTIT-HCM-066**  
Môn học: **[IT301A-KS25] Cấu trúc dữ liệu & giải thuật**  
Buổi học: **Buổi 3 (Session 02 - Thực hành CLI)**  

---

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1 (Xem k lượt gần nhất)** | Số lượt cần xem `k` (`str`, số nguyên dương) | In tối đa `k` lượt mới nhất trước theo định dạng:<br>`<i>. <HH:MM> \| <MÃ THẺ>` (nếu `k > len(logs)` thì in toàn bộ) | - `k` không phải số nguyên dương (`0`, âm, chữ): `Lỗi: Số lượt phải là số nguyên dương`<br>- Nhật ký rỗng: `Chưa có lượt quẹt nào.` |
| **2 (Ghi lượt quẹt mới)** | Mã thẻ (`str`, `VT` + 4 chữ số) và giờ quẹt (`str`, `HH:MM`) | `Đã ghi lượt <MÃ> lúc <HH:MM>. Tổng <tổng> lượt.` (giờ bằng lượt trước vẫn hợp lệ) | - Mã sai dạng: `Lỗi: Mã thẻ phải gồm VT và 4 chữ số`<br>- Giờ sai dạng/ngoài miền (`7:05`, `24:00`, `08:60`, `08-30`): `Lỗi: Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59`<br>- Giờ sớm hơn lượt cuối: `Lỗi: Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)` (nhật ký giữ nguyên) |
| **3 (2 tra cứu)** | Lựa chọn menu phụ (`"1"`/`"2"`); nếu chọn `1` nhập thêm mã thẻ (`str`) | `1`: `Thẻ <MÃ> quẹt <số lượt> lượt.` (không phân biệt hoa/thường)<br>`2`: `Giờ đông nhất: <HH>:00-<HH>:59 với <số lượt> lượt.` | - Bảng rỗng ở giờ đông nhất: `Chưa có lượt quẹt nào.`<br>- Nhiều giờ cùng đông nhất: chọn giờ sớm hơn<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |
| **4 (Đo hiệu năng)** | Không cần nhập thêm (chọn `"4"` ở menu chính) | In bảng thời gian (ms) và hệ số tăng với `n = 20000, 40000, 80000` cho hai hàm `count_card` và `busiest_hour` | Dùng `timeit` chạy lặp 10 lần mỗi mốc, lấy trung bình |
| **Menu chính, menu phụ** | Chuỗi nhập (`str`, `.strip()`) | Chuyển hướng chức năng hoặc thoát (`5`: `Đã lưu nhật ký. Tạm biệt!`) | - Menu chính sai: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`<br>- Menu phụ sai: `Lựa chọn không hợp lệ.` |

---

## 2. Luồng chương trình

```plaintext
Bước 1: Khởi tạo nhật ký mẫu `logs = make_logs()` (8 lượt đã xếp tăng dần theo thời gian).
Bước 2: Lặp vô hạn `while True`:
    2.1. In menu chính (`show_menu()`).
    2.2. Đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
    2.3. Rẽ nhánh:
         - "1" -> `latest_menu(logs)`: kiểm tra `k` là số nguyên dương; gọi `latest(logs, k)` lấy tối đa `k` lượt mới nhất và in.
         - "2" -> `add_menu(logs)`: nhập mã thẻ, giờ quẹt; gọi `add_swipe(...)` trong khối `try...except ValueError` để bắt và in lỗi mà không dừng chương trình.
         - "3" -> `search_menu(logs)`:
             + "1": đọc mã thẻ, gọi `count_card(logs, card)` -> in số lượt.
             + "2": gọi `busiest_hour(logs)` -> in giờ đông nhất (hoặc thông báo rỗng).
             + khác: in "Lựa chọn không hợp lệ.".
         - "4" -> `benchmark_menu()`: gọi `benchmark((20000, 40000, 80000))` và in bảng thời gian (ms) kèm tỉ lệ `x...` so với mức `n` trước đó.
         - "5" -> in "Đã lưu nhật ký. Tạm biệt!" và `break`.
         - khác -> in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.".
```

---

## 3. Big-O

| Thao tác | Thời gian | Bộ nhớ phụ | Lý do |
|---|:---:|:---:|---|
| **Xem `k` lượt gần nhất (`latest`)** | $O(\min(k, n))$ | $O(\min(k, n))$ | Cắt lát tối đa `k` phần tử ở cuối list (trong Python cắt lát cuối mất $O(\min(k, n))$) và đảo ngược tạo danh sách kết quả gồm $\min(k, n)$ bản sao |
| **Ghi lượt mới (`add_swipe`)** | $O(1)$ | $O(1)$ | Chỉ kiểm tra định dạng, so sánh với phần tử cuối `logs[-1]` và `append` vào cuối danh sách động |
| **Đếm lượt của một thẻ (`count_card`)** | $O(n)$ | $O(1)$ | Duyệt tuần tự toàn bộ `n` lượt quẹt và chỉ dùng một biến đếm nguyên |
| **Tìm giờ đông nhất (`busiest_hour`)** | $O(n)$ | $O(1)$ | Duyệt qua `n` lượt quẹt tăng bộ đếm trong mảng cố định 24 phần tử (`[0] * 24`), sau đó duyệt 24 giờ tìm giá trị lớn nhất (24 là hằng số) |

---

## 4. Số đo trên máy của bạn

- **Phiên bản Python, máy đo:** Python 3.9.6 trên macOS (arm64 / Apple Silicon).

| n | Đếm lượt một thẻ (ms) | Giờ đông nhất (ms) |
|:---:|:---:|:---:|
| **20.000** | 1.50 | 1.53 |
| **40.000** | 3.15 (x2.1) | 3.22 (x2.1) |
| **80.000** | 6.19 (x2.0) | 6.24 (x1.9) |

- **Nhận xét:**
  1. **Khi `n` tăng gấp đôi, thời gian tăng khoảng bao nhiêu lần, có khớp Big-O không?**  
     Khi `n` tăng gấp đôi (`20.000 -> 40.000 -> 80.000`), thời gian thực thi của cả hai hàm đều tăng khoảng **1.9 đến 2.1 lần** (xấp xỉ $\times 2.0$). Điều này **khớp hoàn toàn** với độ phức tạp tuyến tính $O(n)$ trên lý thuyết: thời gian chạy tỉ lệ thuận bậc nhất với kích thước dữ liệu đầu vào `n`.
  2. **Vì sao không kết luận từ một lần chạy?**  
     Trong một lần chạy đơn lẻ, thời gian đo thực tế có thể bị nhiễu bởi nhiều yếu tố hệ thống (tiến trình nền của hệ điều hành, dọn rác Garbage Collector của Python, tần số CPU turbo boost/tiết kiệm điện, bộ nhớ đệm CPU cache chưa nóng). Do đó, ta dùng `timeit` chạy lặp nhiều lần (`number=10`) lấy giá trị trung bình và so sánh trên nhiều mức kích thước tăng dần (`20k, 40k, 80k`) mới phản ánh chính xác xu hướng tăng trưởng tiệm cận Big-O.
