# Phân tích và thiết kế ghép chuyến

## 1. Input / Output

| Hàm | Đầu vào | Trả về khi hợp lệ | Trường hợp bẫy |
|---|---|---|---|
| `route_of` | Hai chuỗi điểm đón, điểm đến | Tuple hai chuỗi đã chuẩn hóa | Khoảng trắng hai đầu và chữ thường được chuẩn hóa, chiều ngược giữ khóa khác |
| `match_v1` | `requests: list[tuple[str, str, str]]` | Tuple gồm list cặp khách và list mã khách còn chờ | Cùng tuyến thì ghép theo thứ tự đến, khác chiều thì chờ riêng, cùng khách trên tuyến đang chờ thì bỏ qua, list rỗng trả `([], [])` |
| `match_v2` | Như `match_v1` | Cùng kết quả với `match_v1` | Chuẩn hóa tuyến, giữ thứ tự chờ, bỏ yêu cầu trùng khách trên tuyến đang chờ |
| `match_lines` | Danh sách yêu cầu như trên | List chuỗi `Ghép <mã> + <mã>` và dòng cuối ghi khách còn chờ | Nếu không còn ai thì dòng cuối là `Còn chờ: không có` |

Mỗi yêu cầu gồm mã khách, điểm đón và điểm đến. Hai hàm không sửa danh sách đầu vào. Một khách có thể chờ trên các tuyến khác nhau vì quy tắc bỏ trùng áp dụng cho cùng tuyến.

## 2. Giải pháp 1

Lưu các cặp tuyến và mã khách trong list theo thứ tự chờ. Với mỗi yêu cầu, duyệt list để tìm tuyến, ghép và xóa khách chờ nếu mã khác nhau. Nếu chưa có tuyến thì thêm khách vào cuối.

Ví dụ, KH01 chờ tuyến Mỹ Đình → Nội Bài. KH03 nhập khác kiểu chữ nhưng có cùng tuyến nên ghép với KH01. KH04 đi chiều ngược và tiếp tục chờ.

```text
Với mỗi yêu cầu:
    Chuẩn hóa tuyến
    Duyệt danh sách chờ:
        Nếu cùng tuyến:
            Nếu khác mã khách: thêm cặp, xóa khách chờ
            Dừng duyệt
    Nếu không tìm thấy tuyến: thêm khách vào danh sách chờ
Trả các cặp và mã khách còn chờ
```

## 3. Giải pháp 2

Dùng dict có khóa là tuple tuyến đã chuẩn hóa và giá trị là mã khách chờ. Mỗi tuyến có tối đa một khách chờ, nên có thể tìm trực tiếp bằng khóa. Dict giữ thứ tự thêm khóa để lấy danh sách khách còn chờ đúng thứ tự đặt.

Ví dụ, KH01 được lưu với khóa (MỸ ĐÌNH, NỘI BÀI). KH03 tìm thấy khóa này, tạo cặp rồi xóa khóa. KH04 có khóa chiều ngược nên được lưu riêng.

```text
Với mỗi yêu cầu:
    Chuẩn hóa tuyến
    Tìm khách chờ bằng khóa tuyến
    Nếu có khách và khác mã: thêm cặp, xóa khóa
    Nếu chưa có khách: lưu mã khách theo khóa
Trả các cặp và các giá trị còn trong dict
```

## 4. Đo thời gian và số thao tác

Dữ liệu gồm n yêu cầu trên n tuyến khác nhau, mỗi tuyến có một khách. Dùng `timeit.repeat` với `number=1`, `repeat=3`, lấy thời gian nhỏ nhất của mỗi hàm. Số phép so sánh tuyến được đếm riêng bằng biến đếm, gồm các lần so sánh khi duyệt list của GP1 và các lần gọi phép bằng của khóa dict ở GP2. Khi đếm GP2, bọc tuyến trong một khóa có `__hash__` trả về hash của tuyến và `__eq__` tăng biến đếm trước khi so sánh hai tuyến.

| Kích thước | GP1 (giây) | GP2 (giây) | So sánh GP1 | So sánh GP2 |
|---:|---:|---:|---:|---:|
| 2.000 | 0,250736 | 0,001370 | 1.999.000 | 0 |
| 4.000 | 1,050435 | 0,002861 | 7.998.000 | 0 |
| 8.000 | 3,820112 | 0,003586 | 31.996.000 | 0 |

Máy đo dùng Python 3.14.4, Windows 11 (10.0.26300), Intel64 Family 6 Model 186 Stepping 2. GP2 thực hiện n lần tìm khóa và n lần thêm. Trên dữ liệu đo, khóa khác nhau không cần gọi phép bằng. Số lần so sánh khóa có thể thay đổi khi giá trị băm trùng nhau.

## 5. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Thời gian | Xấu nhất O(n²) do tìm và xóa trong list | Trung bình O(n), xấu nhất O(n²) khi nhiều khóa băm trùng |
| Bộ nhớ phụ | O(n) cho danh sách chờ | O(n) cho dict chờ |
| Kết quả đo | 3,820112 giây ở 8.000 tuyến | 0,003586 giây ở 8.000 tuyến |
| Dễ đọc, bảo trì | Vòng duyệt và thao tác xóa dễ theo dõi | Tra và xóa theo khóa ngắn gọn, cần chú ý thứ tự dict |
| Phù hợp bối cảnh | Dùng được với dữ liệu nhỏ | Phù hợp với nhiều tuyến và yêu cầu ghép nhanh |

Chọn GP2 cho `match_lines` vì thời gian đo thấp hơn nhiều và việc tìm theo tuyến có chi phí trung bình O(1). GP1 vẫn cho cùng kết quả và dễ theo dõi khi chạy tay.

## 6. Chạy tay

Đặt A là Mỹ Đình → Nội Bài, B là Hoàn Kiếm → Nội Bài, C là Nội Bài → Mỹ Đình, D là Cầu Giấy → Hà Đông. Cột chờ GP1 ghi theo thứ tự list, cột GP2 ghi theo thứ tự khóa trong dict. Số so sánh GP2 dưới đây tính phép bằng của khóa khi tìm và xóa, giả sử không trùng giá trị băm giữa các tuyến khác nhau.

| Yêu cầu | Chờ GP1 | Chờ GP2 | Cặp đã ghép | So sánh GP1 | So sánh GP2 |
|---|---|---|---|---:|---:|
| KH01, A | KH01(A) | A: KH01 | Chưa có | 0 | 0 |
| KH02, B | KH01(A), KH02(B) | A: KH01, B: KH02 | Chưa có | 1 | 0 |
| KH03, A | KH02(B) | B: KH02 | KH01 + KH03 | 1 | 2 |
| KH04, C | KH02(B), KH04(C) | B: KH02, C: KH04 | KH01 + KH03 | 1 | 0 |
| KH05, B | KH04(C) | C: KH04 | KH01 + KH03, KH02 + KH05 | 1 | 2 |
| KH06, A | KH04(C), KH06(A) | C: KH04, A: KH06 | KH01 + KH03, KH02 + KH05 | 1 | 0 |
| KH06, A | KH04(C), KH06(A) | C: KH04, A: KH06 | KH01 + KH03, KH02 + KH05 | 2 | 1 |
| KH07, D | KH04(C), KH06(A), KH07(D) | C: KH04, A: KH06, D: KH07 | KH01 + KH03, KH02 + KH05 | 2 | 0 |

Tổng cộng GP1 có 9 phép so sánh tuyến. GP2 có 5 phép bằng theo cách đếm trên và 8 lần tìm khóa. Khi tìm thấy khách khác mã, GP2 dùng thêm một lần xóa khóa.
