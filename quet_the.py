"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    msg = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    s = text.strip()
    if len(s) != 5 or s[2] != ":":
        raise ValueError(msg)
    hh, mm = s[:2], s[3:]
    if not (hh.isdigit() and mm.isdigit()):
        raise ValueError(msg)
    hour, minute = int(hh), int(mm)
    if not (0 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError(msg)
    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0:
        return []
    return [log[:] for log in reversed(logs[-k:])]


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    card_clean = card.strip().upper()
    if len(card_clean) != 6 or not card_clean.startswith("VT") or not card_clean[2:].isdigit():
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")
    minutes = parse_time(time_text)
    if logs and minutes < logs[-1][1]:
        prev_time = to_text(logs[-1][1])
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({prev_time})")
    new_entry = [card_clean, minutes]
    logs.append(new_entry)
    return new_entry


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    target = card.strip().upper()
    count = 0
    for log in logs:
        if log[0].upper() == target:
            count += 1
    return count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    if not logs:
        return None, 0
    hour_counts = [0] * 24
    for log in logs:
        hour_counts[log[1] // 60] += 1
    best_hour = 0
    for h in range(1, 24):
        if hour_counts[h] > hour_counts[best_hour]:
            best_hour = h
    return best_hour, hour_counts[best_hour]


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    results = []
    for n in sizes:
        big_logs = make_big_logs(n)
        t_count = timeit.timeit(lambda: count_card(big_logs, "VT1000"), number=number)
        t_busiest = timeit.timeit(lambda: busiest_hour(big_logs), number=number)
        ms_count = (t_count / number) * 1000.0
        ms_busiest = (t_busiest / number) * 1000.0
        results.append((n, ms_count, ms_busiest))
    return results
