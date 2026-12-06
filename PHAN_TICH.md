# Phân tích và thiết kế: gợi ý combo GrabFood

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem thực đơn | Chọn 1 (str) | Danh sách 7 món dạng mã, tên và giá | Không có |
| 2. Gợi ý combo sát ngân sách | Ngân sách (str) | Combo tổng tiền (k món): danh sách tên món | Không có món vừa ngân sách: Không có món nào vừa ngân sách. Cùng tổng chọn ít món hơn rồi món đứng trước. Sai ngân sách: Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000 |
| 3. Đếm số combo trong ngân sách | Chọn giải pháp 1 hoặc 2, ngân sách (str) | Có (số combo) combo trong (ngân sách). | Không tính combo rỗng; nhỏ hơn món rẻ nhất ra 0. Sai giải pháp: Lựa chọn không hợp lệ. Sai ngân sách: Lỗi: Ngân sách phải là số nguyên từ 10.000 đến 2.000.000 |
| 4. Đo so sánh hai giải pháp | Chọn 4 (str) | Bảng thời gian (ms) của hai giải pháp với 16, 18, 20 món | Không có |
| 5. Thoát | Chọn 5 (str) | Chúc ngon miệng! | Không có |
| Chọn menu sai | Lựa chọn ngoài 1 đến 5 (str) | Không có | Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5. |

## 2. Luồng chương trình

1. Khởi tạo thực đơn mẫu 7 món bằng make_menu().
2. Lặp vô hạn: in menu chính và đọc lựa chọn từ 1 đến 5.
3. Chọn 1: in toàn bộ các món trong thực đơn kèm giá định dạng bằng money().
4. Chọn 2: đọc và kiểm tra ngân sách bằng parse_budget(), gọi best_combo() rồi in combo sát ngân sách nhất hoặc báo không có món vừa ngân sách.
5. Chọn 3: hiện menu phụ chọn giải pháp 1 hoặc 2; nếu hợp lệ thì đọc ngân sách, gọi count_combos_v1() hoặc count_combos_v2() và in số combo.
6. Chọn 4: gọi benchmark() với 16, 18, 20 món (ngân sách 150.000đ) và in bảng thời gian.
7. Chọn 5: in Chúc ngon miệng! và thoát. Mọi ValueError được bắt để in Lỗi: kèm thông báo rồi quay lại menu.

## 3. Hai giải pháp đếm combo

### Giải pháp 1 (cây lời gọi với 3 món)

Ý tưởng: Đệ quy xét lần lượt từng món từ chỉ số 0, mỗi món rẽ đủ 2 nhánh là không chọn và chọn; khi xét hết n món thì đếm 1 nếu tổng giá không vượt ngân sách. Cuối cùng trừ 1 để bỏ tập rỗng. Với n món, giải pháp 1 luôn xét đủ 2^n tập món.

Cây lời gọi với 3 món giá [5, 15, 25] và ngân sách 20 (nghìn đồng), mỗi nút ghi (chỉ số i, tổng hiện tại):

| Tầng | Các lời gọi (i, tổng) | Ghi chú |
|---|---|---|
| 0 | (0, 0) | Bắt đầu xét món 0 (giá 5) |
| 1 | (1, 0), (1, 5) | Bỏ 5 hoặc chọn 5 |
| 2 | (2, 0), (2, 15), (2, 5), (2, 20) | Bỏ 15 hoặc chọn 15 |
| 3 (lá) | (3, 0), (3, 25), (3, 15), (3, 40), (3, 5), (3, 30), (3, 20), (3, 45) | 4 lá không vượt 20 (tổng 0, 15, 5, 20); trừ 1 tập rỗng được 3 combo |

Mã giả:
Nếu budget âm hoặc prices rỗng thì trả về 0
Hàm count_from(i, total):
  Nếu i bằng len(prices) thì trả về 1 nếu total không vượt budget, ngược lại 0
  Trả về count_from(i + 1, total) + count_from(i + 1, total + prices[i])
Trả về count_from(0, 0) - 1

### Giải pháp 2 (nhánh được bỏ qua, vì sao vẫn đúng)

Ý tưởng: Tạo bản sao danh sách giá đã sắp xếp tăng dần (không làm đổi list gốc), tính trước mảng tổng hậu tố từ cuối lên rồi đệ quy theo ngân sách còn lại kết hợp cắt tỉa nhánh; cuối cùng trừ 1 để bỏ tập rỗng.

Các nhánh được bỏ qua và lý do vẫn đúng:
Nhánh vượt ngân sách: khi giá món i lớn hơn ngân sách còn lại thì vì danh sách đã xếp tăng dần, mọi món từ i trở về sau đều đắt hơn ngân sách còn lại nên không thể chọn thêm món nào nữa; dừng ngay và trả về 1 (giữ đúng tập hiện tại).
Nhánh đủ tiền mua hết phần còn lại: khi ngân sách còn lại lớn hơn hoặc bằng tổng hậu tố từ i đến cuối thì mọi tập con của n - i món còn lại đều hợp lệ; trả thẳng 2^(n - i) mà không cần rẽ nhánh tiếp.
Với ví dụ [5, 15, 25] và ngân sách 20: ở mọi nhánh đến i bằng 2 (giá 25 lớn hơn ngân sách còn lại) đều cắt ngay không rẽ nhánh; nhánh chọn 5 và 15 còn 0 nên dừng ngay, kết quả vẫn đúng là 3 combo.

Mã giả:
Nếu budget âm hoặc prices rỗng thì trả về 0
sorted_prices = sorted(prices); tính mảng suffix_sums từ cuối lên
Hàm count_from(i, remaining):
  Nếu i bằng n hoặc sorted_prices[i] lớn hơn remaining thì trả về 1
  Nếu remaining lớn hơn hoặc bằng suffix_sums[i] thì trả về 2^(n - i)
  Trả về count_from(i + 1, remaining) + count_from(i + 1, remaining - sorted_prices[i])
Trả về count_from(0, budget) - 1

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (số đo) | O(2^n), tăng gấp 4 mỗi khi thêm 2 món; 20 món mất 263.71 ms | Cắt tỉa mạnh; 20 món chỉ mất 0.13 ms, 40 món (200.000đ) mất 79.15 ms |
| Bộ nhớ phụ | O(n) cho call stack | O(n) cho bản sao đã sắp xếp, mảng hậu tố và call stack |
| Độ sâu đệ quy | n | Tối đa n (thực tế nhỏ hơn nhiều nhờ cắt nhánh sớm) |
| Độ dễ đọc | Rất ngắn, dễ hiểu | Dài hơn một chút nhưng rõ ràng, dễ bảo trì |
| Phù hợp thực đơn 40 món | Không phù hợp vì 2^40 quá lớn, không thể chạy xong | Rất phù hợp, tính xong 40 món trong dưới 0.1 giây |

Phiên bản Python, máy đo: Python 3.14.4, Windows AMD64 (ngân sách 150.000đ; 40 món với 200.000đ mất 79.15 ms).

| Số món | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 16 | 16.58 | 0.07 |
| 18 | 64.58 | 0.09 |
| 20 | 263.71 | 0.13 |

Lựa chọn và lý do: Chọn giải pháp 2 cho thực đơn chuỗi cửa hàng. Giải pháp 1 duyệt đủ 2^n nhánh nên không thể chạy với 40 món; giải pháp 2 cắt bỏ các nhánh vượt ngân sách và các nhánh đủ tiền mua hết nên nhanh hơn hàng nghìn lần ở 20 món, xử lý 40 món với ngân sách 200.000đ chỉ mất khoảng 79.15 ms (đạt yêu cầu dưới 1 giây) mà vẫn giữ nguyên kết quả chính xác và chỉ tốn O(n) bộ nhớ.
