# Phân tích và thiết kế: tối ưu báo cáo cuối ngày

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `daily_report_fast` | Danh sách đơn hàng orders (list of dict {"code", "buyer", "amount"}) | Dict gồm 5 khóa: total, buyers, best_buyer, big_orders, largest | Hai khách chi bằng nhau: chọn khách xuất hiện trước; hai đơn cao nhất bằng nhau: chọn đơn đứng trước; list orders giữ nguyên không bị sắp xếp lại; danh sách rỗng []: {"total": 0, "buyers": 0, "best_buyer": None, "big_orders": [], "largest": None}; 200.000 đơn chạy trong ~0.06 giây |

## 2. Các phần của bản đang chạy

| Phần | Số bước theo n, k | Big-O | Cách viết lại | Big-O sau khi viết lại |
|---|---|---|---|---|
| Tổng tiền | n | O(n) | Duyệt 1 vòng cộng dồn total | O(n) |
| Đếm khách | 1 + 2 + ... + k (tối đa n * k) | O(n * k) | Tạo bản sao (buyer, idx, amount) rồi sort và đếm số nhóm khác nhau | O(n log n) |
| Khách chi nhiều nhất | n * k | O(n * k) | Cộng dồn từng nhóm buyer liên tiếp trên bản đã sort, giữ khách có idx đầu nhỏ hơn nếu bằng tiền | O(n log n) |
| Đơn lớn | n * n = n^2 | O(n^2) | Tính average = total / len(orders) một lần ở ngoài, rồi duyệt 1 vòng lọc đơn > 2 * average | O(n) |
| Đơn cao nhất | n log n (do sort cả list orders) | O(n log n) | Tìm max ngay trong vòng lặp tính tổng tiền, không gọi orders.sort() | O(n) |

Phần làm báo cáo chạy cả đêm:
Có 3 phần làm báo cáo cực chậm theo cấp số nhân với 200.000 đơn (50.000 khách): phần "Đơn lớn" tính lại sum(...) bên trong vòng lặp mất O(n^2) (~40 tỷ bước), và hai phần "Đếm khách", "Khách chi nhiều nhất" lồng vòng lặp mất O(n * k) (~10 tỷ bước).

## 3. Đo bản đang chạy bằng timeit

| n | Thời gian (giây) | Tỉ lệ so với lần trước |
|---|---|---|
| 1.000 | 0.0300 | - |
| 2.000 | 0.1161 | 3.87 lần |
| 4.000 | 0.4657 | 4.01 lần |

Phiên bản Python và máy đo: Python 3.15.2, máy Intel Core i7-12650H (tạo dữ liệu ngẫu nhiên với k = n / 4 khách, đo bằng timeit trung bình 3 lần). Khi n tăng gấp đôi thì thời gian tăng xấp xỉ 4 lần (2^2 = 4), khẳng định độ phức tạp thực tế là O(n^2).

## 4. Giữ đúng bẫy 1 và bẫy 2
Bẫy 1 (hai khách chi bằng nhau chọn người xuất hiện trước): Trong danh sách bản sao, mỗi đơn được lưu kèm vị trí ban đầu thành bộ (buyer, idx, amount). Khi sort(), các đơn của cùng một khách đứng cạnh nhau và đơn xuất hiện sớm nhất của khách đó luôn đứng đầu nhóm (có group_first_idx nhỏ nhất). Khi so sánh các nhóm, ta chỉ cập nhật best_buyer khi group_spent > best_spent, hoặc khi group_spent == best_spent nhưng group_first_idx < best_first_idx.
Bẫy 2 (hai đơn cùng giá trị cao nhất chọn đơn đứng trước): Khi duyệt từ đầu đến cuối để tìm largest, ta dùng điều kiện so sánh lớn hơn hẳn (amount > largest_amount) nên đơn đến sau có giá trị bằng nhau sẽ không ghi đè đơn đứng trước.

## 5. Độ phức tạp cả báo cáo

| | Thời gian | Bộ nhớ phụ |
|---|---|---|
| Bản đang chạy | O(n^2 + n * k) | O(n) |
| Bản mới | O(n log n) | O(n) |

## Nghiên cứu mở rộng

cProfile: các cột và cách đọc:
Chạy python -m cProfile -s cumtime nghien_cuu.py sẽ in ra bảng thống kê thời gian từng hàm với 6 cột:
ncalls: số lần hàm được gọi (nếu dạng a/b là có đệ quy).
tottime: thời gian chạy riêng bên trong hàm đó (không tính thời gian chờ các hàm con mà nó gọi).
percall (cột 3): bằng tottime chia cho ncalls.
cumtime: tổng thời gian từ lúc vào hàm đến lúc thoát khỏi hàm (tính cả thời gian chạy các hàm con bên trong).
percall (cột 5): bằng cumtime chia cho số lần gọi gốc.
filename:lineno(function): tên tệp, dòng code và tên hàm.

5 dòng đầu của bảng cProfile:

```plaintext
      4/1    0.000    0.000    1.394    1.394 {built-in method builtins.exec}
        1    0.000    0.000    1.394    1.394 nghien_cuu.py:1(<module>)
        1    0.078    0.078    1.382    1.382 bao_cao_ngay.py:4(daily_report)
     3000    0.734    0.000    1.303    0.000 {built-in method builtins.sum}
  9003000    0.569    0.000    0.569    0.000 bao_cao_ngay.py:26(<genexpr>)
```

Có khớp với phân tích ở mục 2 không:
Khớp hoàn toàn. Với 3.000 đơn, cả chương trình mất 1.396 giây thì riêng hàm sum() ở dòng 26 (được gọi 3.000 lần, mỗi lần chạy generator expression 3.001 bước tổng cộng 9.003.000 lần) đã ngốn 1.303 giây (hơn 93% tổng thời gian). Điều này xác nhận phần "Đơn lớn" đặt sum() trong vòng lặp O(n^2) chính là nút thắt lớn nhất, tiếp theo là các vòng lặp kiểm tra khách trong daily_report (0.078 giây tottime).

Nguồn đã đọc:
1. Tài liệu chính thức Python về The Python Profilers (cProfile): https://docs.python.org/3/library/profile.html
2. Real Python / tài liệu hướng dẫn đọc bảng cProfile theo cumtime và tottime: https://realpython.com/python-profiling/
