# Phân tích và thiết kế: tối ưu báo cáo cuối ca

## 1. Input / Output

`summary_fast(trips, top)`

| Trường hợp | Trả về |
|---|---|
| Thường | `(tổng tiền, số cuốc hủy, list mã top cuốc hoàn thành mới nhất trước)` |
| `top = 0` | list mã rỗng |
| `top` lớn hơn số cuốc hoàn thành | trả hết các mã |
| `trips` rỗng | `(0, 0, [])` |
| Trạng thái khác `"CANCELLED"` | vẫn tính là cuốc hoàn thành |
| Hai cuốc giống hệt nhau | vẫn tính đủ, giống bản cũ |
| Mọi trường hợp | không sửa `trips` |

`shift_report(trips, top)`

| Trường hợp | Trả về |
|---|---|
| Có cuốc hoàn thành | `Thu 75.000đ, hủy 2 cuốc, gần nhất: BK4, BK3` |
| Không có cuốc hoàn thành | `Thu 0đ, hủy 0 cuốc, gần nhất: (không có)` |

## 2. Các đoạn của summary_slow

| Đoạn | Việc làm | Thao tác list | Số tham chiếu chép / dịch | Big-O |
|---|---|---|---|---|
| 1 | chép từng cuốc vào `done` | `done = done + [trip]` | mỗi lần chép lại cả list, tổng khoảng n²/2 | O(n²) |
| 2 | lọc cuốc hủy | `done.remove(trip)` | mỗi lần dịch khoảng n phần tử | O(n²) |
| 3 | cộng tiền | `queue.pop(0)` | mỗi lần dịch khoảng n phần tử | O(n²) |
| 4 | đảo mã cuốc | `latest.insert(0, ...)` | mỗi lần dịch khoảng n phần tử | O(n²) |

Đoạn tốn nhất là đoạn 1 vì `+` phải chép lại cả list mỗi lần thêm. Các đoạn `remove`, `pop(0)`, `insert(0, ...)` cũng đắt vì đều phải dịch phần tử. Cộng lại cả bài là O(n²).

## 3. remove với cuốc giống hệt nhau

`remove(trip)` chỉ xóa phần tử **đầu tiên** giống `trip`. Nếu có hai cuốc giống hệt nhau thì nó xóa một cái, cái kia vẫn còn. Vì bản cũ duyệt trên bản sao `list(done)` nên mỗi cuốc hủy bị xóa đúng một lần, kết quả vẫn đúng. Bản nhanh của em không dùng `remove`, chỉ đếm cuốc hủy và bỏ qua nó, nên hai cuốc giống nhau vẫn cho kết quả y như bản cũ.

## 4. Thiết kế summary_fast

| Đoạn bản cũ | Thay bằng |
|---|---|
| `done = done + [trip]` | duyệt `trips` một lần, không chép list |
| `done.remove(trip)` + đếm hủy | gặp `"CANCELLED"` thì tăng biến đếm, không thêm vào list |
| `queue.pop(0)` để cộng tiền | cộng tiền ngay khi duyệt |
| `latest.insert(0, ...)` | `append` mã vào cuối (O(1)), cuối cùng đảo list |
| `latest[:top]` | vẫn cắt `[:top]` |

## 5. Độ phức tạp

| Bản | Thời gian | Bộ nhớ phụ |
|---|---|---|
| summary_slow | O(n²) | O(n) |
| summary_fast | O(n) | O(n) |

## Nghiên cứu mở rộng

`tracemalloc` là module đo bộ nhớ Python cấp phát. `get_traced_memory()` trả về `(hiện tại, đỉnh)` tính bằng byte. Em dùng `timeit` để đo thời gian và `tracemalloc` để đo bộ nhớ đỉnh. Chạy `python nghien_cuu.py` ra kết quả:

| n | Thời gian chậm | Thời gian nhanh | Bộ nhớ đỉnh chậm | Bộ nhớ đỉnh nhanh |
|---|---|---|---|---|
| 2.000 | 0.021647 s | 0.000246 s | 32.056 B | 28.040 B |
| 4.000 | 0.095544 s | 0.000346 s | 64.056 B | 56.728 B |
| 8.000 | 0.391494 s | 0.001068 s | 128.056 B | 114.560 B |

Phiên bản Python và máy đo: Python 3.14.5 trên macOS 12.7.6.

Nhìn bảng thấy: khi n gấp đôi, thời gian bản chậm tăng khoảng 4 lần (0.022 → 0.096 → 0.391), đúng với O(n²). Bản nhanh tăng khoảng 2 lần (số rất nhỏ nên có nhiễu), đúng với O(n). Bộ nhớ đỉnh của cả hai đều tăng khoảng 2 lần, đúng với O(n).

Giải thích gửi nhóm sản phẩm: bản cũ chậm vì mỗi lần thêm hay xóa lại phải chép/dịch cả danh sách, nên số cuốc gấp đôi thì thời gian gấp bốn. Bản mới chỉ duyệt danh sách một lần nên số cuốc gấp đôi thì thời gian chỉ gấp đôi. Vì vậy với 200.000 cuốc bản mới chạy trong khoảng một phần giây thay vì rất lâu, mà bộ nhớ chỉ tăng tuyến tính và vẫn khớp từng con số với bản cũ.

Nguồn đã đọc:

1. Python docs — `tracemalloc`: https://docs.python.org/3/library/tracemalloc.html
2. Python docs — `timeit`: https://docs.python.org/3/library/timeit.html
