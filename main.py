"""Chương trình menu: GrabFood Combo Advisor CLI."""
from combo import (make_menu, format_money, parse_budget, best_combo,
                   count_combos_v1, count_combos_v2, measure)

MENU = """===== GRABFOOD - CƠM TẤM PHÚC LỘC THỌ =====
1. Xem thực đơn
2. Gợi ý combo sát ngân sách
3. Đếm số combo trong ngân sách
4. Đo so sánh hai giải pháp
5. Thoát"""


def ask_budget():
    """Hỏi ngân sách; trả về số hợp lệ hoặc None (đã in lỗi)."""
    value = parse_budget(input("Ngân sách (đồng): "))
    if value is None:
        print("Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000 đồng")
    return value


def chuc_nang_1(menu):
    for ma, ten, gia in menu:
        print(f"{ma} | {ten} | {format_money(gia)}")


def chuc_nang_2(menu):
    ngan_sach = ask_budget()
    if ngan_sach is None:
        return
    ket_qua = best_combo(menu, ngan_sach)
    if ket_qua is None:
        print("Không có món nào vừa ngân sách.")
        return
    tong, mon = ket_qua
    ten_mon = ", ".join(m[1] for m in mon)
    print(f"Combo {format_money(tong)[:-1]}đ ({len(mon)} món): {ten_mon}")


def chuc_nang_3(menu):
    print("1. Giải pháp 1  2. Giải pháp 2")
    chon = input("Chọn giải pháp: ").strip()
    if chon not in ("1", "2"):
        print("Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.")
        return
    ngan_sach = ask_budget()
    if ngan_sach is None:
        return
    gia = [m[2] for m in menu]
    ham = count_combos_v1 if chon == "1" else count_combos_v2
    print(f"Có {ham(gia, ngan_sach)} combo trong {format_money(ngan_sach)[:-1]}đ.")


def chuc_nang_4():
    print("số món | giải pháp 1 (ms) | giải pháp 2 (ms)")
    for n in (16, 18, 20):
        ms1, ms2 = measure(n, 150000)
        print(f"{n} | {ms1:.1f} | {ms2:.2f}")


def main():
    menu = make_menu()
    print(MENU)
    while True:
        try:
            chon = input("Chọn chức năng (1-5): ").strip()
            if chon == "5":
                print("Tạm biệt!")
                break
            elif chon == "1":
                chuc_nang_1(menu)
            elif chon == "2":
                chuc_nang_2(menu)
            elif chon == "3":
                chuc_nang_3(menu)
            elif chon == "4":
                chuc_nang_4()
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except EOFError:
            break
        except Exception as loi:  # không dừng chương trình vì bất kỳ lỗi nào
            print(f"Lỗi: {loi}")
        print()


if __name__ == "__main__":
    main()
