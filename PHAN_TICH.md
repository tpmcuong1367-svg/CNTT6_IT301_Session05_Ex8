# PHÂN TÍCH – GrabFood Combo Advisor CLI

## 1. Input / Output từng chức năng

| CN | Input | Output thường | Bẫy |
|----|-------|---------------|-----|
| 1 | không | 7 dòng `Mã \| Tên \| Giá` (giá dạng `55.000đ`) | – |
| 2 | ngân sách 10.000–2.000.000 | `Combo <tổng> (<k> món): <tên món>, ...` | Không combo nào vừa → `Không có món nào vừa ngân sách.`; cùng tổng → ít món hơn, rồi món đứng trước; ngân sách sai → `Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000 đồng` |
| 3 | giải pháp (1/2) + ngân sách | `Có <số> combo trong <ngân sách>.` | Menu phụ sai → `Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.`; ngân sách sai → thông báo lỗi như trên; ngân sách < món rẻ nhất → 0; ngân sách 5.000đ → đúng 1 combo (Trà đá), combo rỗng không tính |
| 4 | không | Bảng thời gian 2 giải pháp với 16, 18, 20 món, ngân sách 150.000đ | – |
| 5 | – | Thoát | Menu sai → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

**Luồng chương trình (mã giả)**
```
in menu
lặp:
    đọc lựa chọn
    "5": thoát
    "1": in thực đơn
    "2": đọc ngân sách -> sai: in lỗi | đúng: best_combo -> in kết quả hoặc "Không có món nào..."
    "3": đọc giải pháp -> sai: in lỗi; đọc ngân sách -> sai: in lỗi
         đúng: gọi count_combos_v1/v2 -> in số combo
    "4": đo 16, 18, 20 món rồi in bảng
    khác: in "Lựa chọn không hợp lệ..."
    (mọi ngoại lệ đều bắt lại, không dừng chương trình)
```

## 2. Hai giải pháp đếm combo

### Giải pháp 1 – duyệt lấy/bỏ từng món
`go(i, còn)`: tới hết món → tính 1 tập; ngược lại = `go(i+1, còn)` (bỏ món i) + `go(i+1, còn − giá[i])` (lấy món i, chỉ khi giá[i] ≤ còn). Kết quả trừ 1 (tập rỗng).

Cây lời gọi với 3 món (giá a, b, c; ngân sách đủ lớn), mỗi nút là `(i, còn)`:
```
(0,B)
├─ bỏ a: (1,B)
│   ├─ bỏ b: (2,B)  ├─ bỏ c → 1   └─ lấy c → 1
│   └─ lấy b: (2,B-b) ├─ bỏ c → 1  └─ lấy c → 1
└─ lấy a: (1,B-a)
    ├─ bỏ b: (2,B-a) ├─ bỏ c → 1  └─ lấy c → 1
    └─ lấy b: (2,B-a-b) ├─ bỏ c → 1 └─ lấy c → 1
```
8 lá = 2³ tập. Tổng quát giải pháp 1 xét **tối đa 2ⁿ tập** (mọi tập có tổng ≤ ngân sách, nên thời gian tỉ lệ với số combo đếm được). Với n = 40 là hàng nghìn tỉ tập → không chạy xong.

### Giải pháp 2 – đệ quy có nhớ + cắt nhánh
Cùng cách chia lấy/bỏ nhưng:
1. **Nhớ** kết quả theo `(i, còn)` bằng `lru_cache`: hai cách chọn khác nhau dẫn tới cùng `(i, còn)` chỉ tính một lần.
2. **Cắt nhánh 1:** nếu `còn ≥ tổng giá các món từ i đến cuối` → mọi tập con của phần còn lại đều vừa → trả luôn `2^(n−i)` mà không duyệt.
3. **Cắt nhánh 2:** sắp giá tăng dần; nếu `còn < giá[i]` (món rẻ nhất còn lại cũng không vừa) → chỉ còn tập rỗng → trả 1.
4. Chia giá và ngân sách cho ước chung lớn nhất (thực đơn bội của 1.000đ → ngân sách 200.000đ thành 200) để số trạng thái nhỏ (≤ n × ngân sách/ƯCLN).

**Vì sao vẫn đúng:** thứ tự các món không ảnh hưởng số tập con có tổng ≤ ngân sách nên sắp xếp an toàn; nhánh 2 và nhánh 3 chỉ trả đúng số tập con mà nhánh đó sẽ đếm (2^(n−i) tập, hoặc duy nhất tập rỗng); nhớ kết quả chỉ dùng lại giá trị của cùng bài toán con `(i, còn)`. Sắp xếp và chia ƯCLN thực hiện trên bản sao nên không làm đổi list giá gốc. Đã kiểm tra tự động: 300 ca ngẫu nhiên hai giải pháp cho cùng kết quả.

## 3. So sánh và số đo

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Ý tưởng | Lấy/bỏ từng món, duyệt mọi tập vừa ngân sách | Lấy/bỏ + nhớ `(i, còn)` + cắt nhánh |
| Độ phức tạp thời gian | O(số combo) ≤ O(2ⁿ) | ≤ O(n × ngân sách/ƯCLN) trạng thái |
| Bộ nhớ | O(n) (độ sâu đệ quy) | O(số trạng thái) cho bộ nhớ đệm |
| Độ dễ viết/kiểm chứng | Rất dễ, ngắn | Phức tạp hơn (ƯCLN, cắt nhánh) |
| Thực đơn 40 món, 200.000đ | Không chạy xong | ≈ 2 ms |

**Số đo chức năng 4 (máy của mình, ngân sách 150.000đ, thực đơn giả lập):**

| số món | giải pháp 1 (ms) | giải pháp 2 (ms) |
|---|---|---|
| 16 | 8.0 | 0.33 |
| 18 | 28.4 | 0.38 |
| 20 | 95.0 | 1.25 |

Giải pháp 1 tăng ~3,4 lần mỗi khi thêm 2 món, giải pháp 2 gần như không đổi. Số đo thay đổi theo máy; hãy chạy lại và ghi số trên máy bạn.

**Lựa chọn:** dùng **giải pháp 2** cho đếm số combo vì chạy được cả thực đơn 40 món; giải pháp 1 chỉ dùng để đối chứng kết quả trên thực đơn nhỏ. (Lưu ý: nếu giá không chia chẵn cho một ước chung lớn như 1.000đ thì số trạng thái lớn hơn, nhưng vẫn có cận O(n × ngân sách).) Còn `best_combo` dùng duyệt đệ quy lấy/bỏ vì thực đơn quán chỉ 7 món.
