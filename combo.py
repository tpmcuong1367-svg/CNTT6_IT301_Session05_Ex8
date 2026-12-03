"""Các hàm nghiệp vụ cho GrabFood Combo Advisor (không input/print)."""
import time
from functools import lru_cache
from math import gcd


def make_menu():
    """Có sẵn: thực đơn mẫu 7 món, mỗi món là [mã, tên, giá]."""
    return [
        ["CT01", "Cơm tấm sườn", 55000],
        ["CT02", "Cơm tấm sườn bì chả", 69000],
        ["CT03", "Canh khổ qua", 25000],
        ["CT04", "Trà đá", 5000],
        ["CT05", "Chả trứng thêm", 15000],
        ["CT06", "Nước sâm", 18000],
        ["CT07", "Sườn thêm", 30000],
    ]


def format_money(amount):
    """55000 -> '55.000đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_budget(text):
    """Chuyển chuỗi thành ngân sách nguyên 10.000..2.000.000; sai thì trả None."""
    try:
        value = int(text.strip())
    except (ValueError, AttributeError):
        return None
    if 10000 <= value <= 2000000:
        return value
    return None


def best_combo(menu, budget):
    """Combo có tổng giá lớn nhất không vượt ngân sách.

    Cùng tổng: ít món hơn; vẫn bằng: món đứng trước trong thực đơn
    (so sánh dãy chỉ số). Trả về (tổng, [món, ...]) hoặc None nếu không có.
    """
    best = {"key": None, "total": 0, "items": []}

    def explore(index, total, chosen):
        if index == len(menu):
            if chosen:  # combo rỗng không tính
                key = (-total, len(chosen), tuple(chosen))
                if best["key"] is None or key < best["key"]:
                    best["key"] = key
                    best["total"] = total
                    best["items"] = [menu[i] for i in chosen]
            return
        price = menu[index][2]
        if total + price <= budget:  # nhánh lấy món (chỉ khi còn vừa)
            explore(index + 1, total + price, chosen + [index])
        explore(index + 1, total, chosen)  # nhánh bỏ món

    explore(0, 0, [])
    if best["key"] is None:
        return None
    return best["total"], best["items"]


def count_combos_v1(prices, budget):
    """Giải pháp 1: duyệt từng món lấy/bỏ, xét lần lượt MỌI tập có tổng <= ngân sách."""
    def go(index, remaining):
        if index == len(prices):
            return 1  # một tập hợp lệ (có thể là tập rỗng)
        dem = go(index + 1, remaining)  # bỏ món
        if prices[index] <= remaining:  # lấy món nếu còn vừa
            dem += go(index + 1, remaining - prices[index])
        return dem

    return go(0, budget) - 1  # trừ tập rỗng


def count_combos_v2(prices, budget):
    """Giải pháp 2: đệ quy nhớ theo (món thứ i, ngân sách còn lại) + cắt nhánh.

    Sắp giá tăng dần (trên bản sao, không đổi list gốc) và chia cho ước chung
    lớn nhất để rút gọn số trạng thái.
    """
    if not prices:
        return 0
    gia = sorted(prices)
    uoc = 0
    for g in gia:
        uoc = gcd(uoc, g)
    gia = [g // uoc for g in gia]
    n = len(gia)
    # tong_con[i] = tổng giá các món từ i đến cuối
    tong_con = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        tong_con[i] = tong_con[i + 1] + gia[i]

    @lru_cache(maxsize=None)
    def go(index, remaining):
        if remaining >= tong_con[index]:
            return 2 ** (n - index)  # lấy tùy ý các món còn lại đều vừa
        if remaining < gia[index]:
            return 1  # món rẻ nhất còn lại cũng không vừa: chỉ còn tập rỗng
        # bỏ món index + lấy món index
        return go(index + 1, remaining) + go(index + 1, remaining - gia[index])

    return go(0, budget // uoc) - 1


def fake_prices(n):
    """Giá giả lập cho n món (bội của 1.000đ, từ 5.000 đến 24.000)."""
    return [(5 + (i * 7) % 20) * 1000 for i in range(n)]


def measure(n, budget=150000):
    """Trả về (ms giải pháp 1, ms giải pháp 2) trên thực đơn giả lập n món."""
    gia = fake_prices(n)
    t0 = time.perf_counter()
    kq1 = count_combos_v1(gia, budget)
    ms1 = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    kq2 = count_combos_v2(gia, budget)
    ms2 = (time.perf_counter() - t0) * 1000
    if kq1 != kq2:
        raise ValueError("Hai giải pháp cho kết quả khác nhau")
    return ms1, ms2
