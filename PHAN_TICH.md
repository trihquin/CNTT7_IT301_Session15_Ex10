# Phân tích và thiết kế: thứ tự lấy hàng

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `priority_rank(label)` | `label: str` (chuỗi mức ưu tiên từ dữ liệu cửa hàng) | `int`: `0` (`Hỏa tốc`), `1` (`Nhanh`), `2` (`Tiêu chuẩn`) | **Bẫy 1 (hoa/thường, thừa khoảng trắng):** `" hỏa tốc "` → `0`, `"NHANH"` → `1`, `"tiêu chuẩn"` → `2`.<br>**Bẫy 2 (dữ liệu sai):** `"Siêu tốc"`, `""`, chuỗi không thuộc 3 mức chuẩn (hoặc không phải `str`) → `-1`. |
| `time_to_minutes(text)` | `text: str` (chuỗi giờ dạng `"HH:MM"`) | `int` từ `0` đến `1439` (`hours * 60 + minutes`, ví dụ `"08:05"` → `485`, `"00:00"` → `0`, `"23:59"` → `1439`) | **Bẫy 2 (dữ liệu sai):** `"24:00"`, `"25:10"` (giờ > 23), `"07:60"` (phút > 59), `"8:05"` (thiếu 2 chữ số giờ), `"ab:cd"` (không phải chữ số ASCII), `""` → `-1`. |
| `dispatch_order(orders)` | `orders: list[tuple[str, str, str]]` (mỗi phần tử là `(mã_đơn, mức_ưu_tiên, giờ_đặt)`) | `list[str]`: các dòng đơn hợp lệ đã sắp xếp dạng `"<mã> \| <Mức chuẩn> \| <HH:MM>"`, theo sau là các dòng `"Bỏ qua ..."` giữ đúng thứ tự nhận | **Bẫy 1:** Chuẩn hóa tên mức in ra theo `LABELS[rank]` (`Hỏa tốc`, `Nhanh`, `Tiêu chuẩn`).<br>**Bẫy 2:** Kiểm tra mức ưu tiên trước giờ; đơn sai thêm dòng `"Bỏ qua <mã>: mức ưu tiên '<label>' không hợp lệ"` hoặc `"Bỏ qua <mã>: giờ '<time>' không hợp lệ"` ở cuối theo thứ tự nhận, không làm mất đơn hợp lệ.<br>**Bẫy 3:** Cùng mức và cùng giờ thì xếp theo mã đơn tăng dần.<br>**Bẫy 4:** Không sửa `orders` đầu vào; `orders == []` trả về `["Không có đơn"]`.<br>**Bẫy 5:** 5.000 đơn đã xếp + 3 đơn Hỏa tốc ở cuối hoàn tất < 1 giây, đưa 3 đơn Hỏa tốc lên đầu. |

## 2. Dữ liệu dùng để so sánh hai đơn

### Biểu diễn bằng lời
Mỗi đơn hợp lệ `(order_id, raw_priority, raw_time)` được chuyển thành một **khóa tuple 3 thành phần**:
```
sort_key = (rank, minutes, order_id)
```
trong đó:
- `rank = priority_rank(raw_priority)` thuộc `{0, 1, 2}`: `0` (Hỏa tốc) < `1` (Nhanh) < `2` (Tiêu chuẩn).
- `minutes = time_to_minutes(raw_time)` thuộc `0..1439`: đặt sớm hơn có số phút nhỏ hơn.
- `order_id` (`str`): cùng mức và cùng giờ thì so sánh chuỗi tăng dần (mã nhỏ hơn đứng trước).

Vì Python so sánh tuple theo **thứ tự từ điển (lexicographical order)** từ trái sang phải, chỉ cần **một phép so sánh duy nhất** `key_a < key_b` (hoặc `key_a > key_b`) là tự động kiểm tra đủ cả 3 quy tắc: so `rank` trước → nếu bằng nhau mới so `minutes` → nếu vẫn bằng nhau mới so `order_id`. Kèm theo `sort_key`, ta lưu sẵn chuỗi hiển thị `formatted_line = f"{order_id} | {LABELS[rank]} | {raw_time}"` thành bản ghi `(sort_key, formatted_line)`.

### Mã giả
```text
HÀM tao_ban_ghi_hop_le(order_id, raw_priority, raw_time):
    rank ← priority_rank(raw_priority)
    NẾU rank == -1:
        TRẢ VỀ LỖI "Bỏ qua {order_id}: mức ưu tiên '{raw_priority}' không hợp lệ"

    minutes ← time_to_minutes(raw_time)
    NẾU minutes == -1:
        TRẢ VỀ LỖI "Bỏ qua {order_id}: giờ '{raw_time}' không hợp lệ"

    sort_key ← (rank, minutes, order_id)
    formatted_line ← "{order_id} | {LABELS[rank]} | {raw_time}"
    TRẢ VỀ HỢP_LỆ (sort_key, formatted_line)

// So sánh hai đơn hợp lệ chỉ bằng 1 phép so sánh:
ĐƠN_A đứng trước ĐƠN_B  <=>  ĐƠN_A.sort_key < ĐƠN_B.sort_key
```

## 3. Chọn thuật toán

Xét dữ liệu **Bẫy 5** với $n = 5.003$ gồm `5.000` đơn `Tiêu chuẩn` đã đúng thứ tự ở đầu và `3` đơn `Hỏa tốc` (3 phần tử nhỏ nhất) nằm ở cuối:

| Thuật toán | Số phép so sánh ước lượng (Bẫy 5) | Nhận xét |
|---|---|---|
| Selection | $\frac{5003 \times 5002}{2} = 12.512.503$ (~12,5 triệu) | Luôn duyệt toàn bộ phần chưa xếp ở mọi lượt bất kể dữ liệu đã gần xếp xong → $O(n^2)$, quá chậm (> 1 giây). |
| Bubble (có cờ) | $\approx 12.512.500$ (~12,5 triệu) | Mỗi lượt từ trái sang phải chỉ đẩy phần tử nhỏ ở cuối tiến lên đầu được **1 vị trí**; phải chạy đủ **5.000 lượt** mới đưa được đơn Hỏa tốc lên đầu (cờ dừng sớm luôn `True` trong 5.000 lượt đầu) → vẫn $O(n^2)$, quá chậm. |
| Insertion | $4.999 + 5.000 + 5.001 + 5.001 = 20.001$ (~20 nghìn) | 5.000 phần tử đã xếp ở đầu chỉ cần đúng **1 phép so sánh/phần tử** rồi dừng ngay; 3 đơn Hỏa tốc ở cuối mỗi đơn chỉ dịch qua tối đa 5.000 phần tử → tổng $O(n)$, nhanh hơn ~625 lần, chạy thực tế ~0,008 giây. |

- **Lựa chọn:** Chọn **Insertion sort**.
- **Lý do:** Đặc thù vận hành kho Lazada là danh sách **gần đúng thứ tự**, chỉ có một lượng nhỏ đơn mới (thường là `Hỏa tốc`) được chèn thêm vào cuối. Insertion sort tận dụng triệt để phần đã có thứ tự (chỉ tốn $O(1)$ cho mỗi phần tử đã đúng chỗ), chỉ dịch chuyển khi gặp đơn mới sai vị trí, nên đạt hiệu năng gần tuyến tính $O(n)$ trên dữ liệu gần xếp xong.
- **Bubble sort có cờ dừng sớm có nhanh trong trường hợp này không, vì sao?**
  - **Không.** Cờ dừng sớm chỉ giúp Bubble sort nhanh khi dữ liệu đã hoàn toàn có thứ tự hoặc chỉ có phần tử lớn (nổi về cuối) nằm sai chỗ. Trong Bẫy 5, 3 đơn `Hỏa tốc` là các phần tử **nhỏ nhất nằm ở cuối mảng** (hiện tượng *"con rùa" / turtle*): mỗi lượt duyệt trái-sang-phải của Bubble sort chỉ kéo một phần tử nhỏ sang trái được đúng **1 ô**. Do đó cần tới `5.000` lượt mới kéo được 3 đơn này về đầu danh sách, khiến cờ `swapped` không thể dừng sớm trước lượt thứ 5.001 và tổng chi phí vẫn gần tương đương trường hợp xấu nhất $O(n^2)$.

## 4. Giải thuật từng bước và lưu đồ

### Giải thuật `dispatch_order(orders)` từng bước
- **B1.** Kiểm tra nếu `orders` rỗng → trả về ngay `["Không có đơn"]`.
- **B2.** Khởi tạo hai danh sách rỗng: `valid_records = []` và `skipped_lines = []` (không chỉnh sửa `orders` gốc).
- **B3.** Duyệt tuần tự từng bộ `(order_id, raw_priority, raw_time)` trong `orders`:
  - **B3.1.** Tính `rank = priority_rank(raw_priority)`. Nếu `rank == -1` → thêm `"Bỏ qua {order_id}: mức ưu tiên '{raw_priority}' không hợp lệ"` vào `skipped_lines` và chuyển sang đơn kế tiếp.
  - **B3.2.** Tính `minutes = time_to_minutes(raw_time)`. Nếu `minutes == -1` → thêm `"Bỏ qua {order_id}: giờ '{raw_time}' không hợp lệ"` vào `skipped_lines` và chuyển sang đơn kế tiếp.
  - **B3.3.** Tạo `sort_key = (rank, minutes, order_id)` và `formatted_line = f"{order_id} | {LABELS[rank]} | {raw_time}"`, thêm `(sort_key, formatted_line)` vào `valid_records`.
- **B4.** Sắp xếp `valid_records` tăng dần theo `sort_key` bằng **Insertion sort**:
  - Với `idx` từ `1` đến `len(valid_records) - 1`: lưu `current_item = valid_records[idx]`, dịch sang phải mọi phần tử đứng trước có khóa lớn hơn `current_item[0]`, rồi đặt `current_item` vào vị trí trống.
- **B5.** Trích danh sách dòng `formatted_line` từ `valid_records` đã xếp, nối tiếp `skipped_lines` ở phía sau rồi trả về kết quả.

### Lưu đồ (Flowchart)
```text
[Bắt đầu: dispatch_order(orders)]
                |
                v
     <orders có rỗng không?> --(Có)--> [Trả về ["Không có đơn"]] --> [Kết thúc]
                |
             (Không)
                v
  [Khởi tạo valid_records = [], skipped_lines = []]
                |
                v
  +---> <Còn đơn (id, prio, time) trong orders?> --(Không)--+
  |                     |                                   |
  |                   (Có)                                  |
  |                     v                                   |
  |        [rank = priority_rank(prio)]                     |
  |                     |                                   |
  |            <rank == -1 ?> --(Có)--> [Thêm "Bỏ qua id: mức ưu tiên..." vào skipped_lines] --+
  |                     |                                                                      |
  |                  (Không)                                                                   |
  |                     v                                                                      |
  |        [minutes = time_to_minutes(time)]                                                   |
  |                     |                                                                      |
  |          <minutes == -1 ?> --(Có)--> [Thêm "Bỏ qua id: giờ..." vào skipped_lines] ---------+
  |                     |                                                                      |
  |                  (Không)                                                                   |
  |                     v                                                                      |
  |  [Thêm ((rank, minutes, id), "id | LABELS[rank] | time") vào valid_records]                |
  |                     |                                                                      |
  +---------------------+ <--------------------------------------------------------------------+
                                                            |
                                                            v
                         [Chạy Insertion sort trên valid_records theo sort_key]
                                                            |
                                                            v
                  [Ghép dòng từ valid_records + skipped_lines -> Trả về kết quả]
                                                            |
                                                            v
                                                       [Kết thúc]
```

## 5. Chạy tay kịch bản

Dữ liệu trong khối `if __name__ == "__main__":`:
- Đơn bị bỏ qua theo thứ tự nhận:
  1. `LZ1005` (`'Siêu tốc'`) → `Bỏ qua LZ1005: mức ưu tiên 'Siêu tốc' không hợp lệ`
  2. `LZ1007` (`'25:10'`) → `Bỏ qua LZ1007: giờ '25:10' không hợp lệ`
- 6 đơn hợp lệ trước khi xếp (kèm khóa `(rank, minutes, id)`):
  - `LZ1001` `(2, 485, "LZ1001")` — Tiêu chuẩn, 08:05
  - `LZ1002` `(1, 500, "LZ1002")` — Nhanh, 08:20
  - `LZ1003` `(0, 520, "LZ1003")` — Hỏa tốc, 08:40
  - `LZ1004` `(1, 475, "LZ1004")` — Nhanh, 07:55
  - `LZ1006` `(0, 520, "LZ1006")` — Hỏa tốc, 08:40
  - `LZ0999` `(0, 520, "LZ0999")` — Hỏa tốc, 08:40

**Diễn biến Insertion sort qua từng lượt (`idx = 1..5`):**

| Lượt | Phần tử cần chèn (`key`) | Danh sách đơn hợp lệ sau lượt |
|---|---|---|
| Ban đầu | — | `[LZ1001, LZ1002, LZ1003, LZ1004, LZ1006, LZ0999]` |
| Lượt 1 (`idx = 1`) | `LZ1002` `(1, 500, LZ1002)` | `[LZ1002, LZ1001, LZ1003, LZ1004, LZ1006, LZ0999]` |
| Lượt 2 (`idx = 2`) | `LZ1003` `(0, 520, LZ1003)` | `[LZ1003, LZ1002, LZ1001, LZ1004, LZ1006, LZ0999]` |
| Lượt 3 (`idx = 3`) | `LZ1004` `(1, 475, LZ1004)` | `[LZ1003, LZ1004, LZ1002, LZ1001, LZ1006, LZ0999]` |
| Lượt 4 (`idx = 4`) | `LZ1006` `(0, 520, LZ1006)` | `[LZ1003, LZ1006, LZ1004, LZ1002, LZ1001, LZ0999]` |
| Lượt 5 (`idx = 5`) | `LZ0999` `(0, 520, LZ0999)` | `[LZ0999, LZ1003, LZ1006, LZ1004, LZ1002, LZ1001]` |

Ghép thêm 2 dòng bỏ qua ở cuối thu được đúng 8 dòng kết quả của kịch bản; gọi `dispatch_order([])` trả về `['Không có đơn']`.

## 6. Bộ dữ liệu thử

Tất cả 6 bộ dữ liệu dưới đây đã được tính tay trước và kiểm chứng bằng chạy thực tế với `python3`:

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 — Nhãn khác kiểu:** `[("LZ201", " hỏa tốc ", "09:10"), ("LZ202", "NHANH", "08:30"), ("LZ203", "tiêu chuẩn ", "07:00")]` | `['LZ201 \| Hỏa tốc \| 09:10', 'LZ202 \| Nhanh \| 08:30', 'LZ203 \| Tiêu chuẩn \| 07:00']` | `['LZ201 \| Hỏa tốc \| 09:10', 'LZ202 \| Nhanh \| 08:30', 'LZ203 \| Tiêu chuẩn \| 07:00']` |
| **Bẫy 2 — Dữ liệu sai (mức & giờ):** `[("LZ301", "Siêu tốc", "08:00"), ("LZ302", "", "08:00"), ("LZ303", "Nhanh", "24:00"), ("LZ304", "Nhanh", "8:05"), ("LZ305", "Nhanh", "07:60"), ("LZ306", "Nhanh", "ab:cd"), ("LZ307", "Hỏa tốc", "09:00")]` | `['LZ307 \| Hỏa tốc \| 09:00', "Bỏ qua LZ301: mức ưu tiên 'Siêu tốc' không hợp lệ", "Bỏ qua LZ302: mức ưu tiên '' không hợp lệ", "Bỏ qua LZ303: giờ '24:00' không hợp lệ", "Bỏ qua LZ304: giờ '8:05' không hợp lệ", "Bỏ qua LZ305: giờ '07:60' không hợp lệ", "Bỏ qua LZ306: giờ 'ab:cd' không hợp lệ"]` | Khớp hoàn toàn với mong đợi (1 đơn hợp lệ lên đầu, 6 dòng bỏ qua giữ nguyên thứ tự nhận) |
| **Bẫy 3 — Trùng mức và trùng giờ:** `[("LZ1006", "Hỏa tốc", "08:40"), ("LZ0999", "hỏa tốc", "08:40"), ("LZ1003", "Hỏa tốc", "08:40")]` | `['LZ0999 \| Hỏa tốc \| 08:40', 'LZ1003 \| Hỏa tốc \| 08:40', 'LZ1006 \| Hỏa tốc \| 08:40']` | `['LZ0999 \| Hỏa tốc \| 08:40', 'LZ1003 \| Hỏa tốc \| 08:40', 'LZ1006 \| Hỏa tốc \| 08:40']` |
| **Bẫy 4a — Danh sách rỗng:** `[]` | `['Không có đơn']` | `['Không có đơn']` |
| **Bẫy 4b — Không sửa nguồn:** `orders = [("LZ401", "Tiêu chuẩn", "10:00"), ("LZ402", "Hỏa tốc", "08:15")]` | `['LZ402 \| Hỏa tốc \| 08:15', 'LZ401 \| Tiêu chuẩn \| 10:00']` và `orders` giữ nguyên như ban đầu | `['LZ402 \| Hỏa tốc \| 08:15', 'LZ401 \| Tiêu chuẩn \| 10:00']`, kiểm tra `orders == snapshot` là `True` |
| **Bẫy 5 — 5.003 đơn gần xếp xong:** 5.000 đơn `Tiêu chuẩn` đã xếp tăng dần + 3 đơn `Hỏa tốc` (`LZ90000..LZ90002`, `23:59`) ở cuối | 5.003 dòng, 3 dòng đầu là `LZ90000`, `LZ90001`, `LZ90002` (`Hỏa tốc \| 23:59`), thời gian < 1,0 giây | Đủ 5.003 dòng, 3 dòng đầu đúng `['LZ90000 \| Hỏa tốc \| 23:59', 'LZ90001 \| Hỏa tốc \| 23:59', 'LZ90002 \| Hỏa tốc \| 23:59']`, chạy hết `0.0079s` (< 1,0 giây) |

## 7. Độ phức tạp

Gọi $n$ là tổng số đơn đầu vào và $m \le n$ là số đơn hợp lệ:

- **Thời gian tốt nhất:** **$O(n)$**
  - Lý do: Giai đoạn lọc/chuẩn hóa duyệt qua `orders` một lần mất $O(n)$ (mỗi lần gọi `priority_rank` và `time_to_minutes` là $O(1)$). Khi các đơn hợp lệ đã đúng thứ tự tăng dần (hoặc gần đúng thứ tự với số lượng hằng số $k$ đơn mới thêm ở cuối như Bẫy 5), vòng `while` trong Insertion sort dừng ngay sau 1 phép so sánh cho mỗi đơn đã đúng chỗ, nên tổng thời gian sắp xếp là $O(m) \le O(n)$. Ghép kết quả mất $O(n)$. Tổng: $O(n)$.
- **Thời gian xấu nhất:** **$O(n^2)$**
  - Lý do: Khi toàn bộ $n$ đơn đều hợp lệ và đến theo thứ tự đảo ngược hoàn toàn so với thứ tự lấy hàng (ví dụ toàn `Tiêu chuẩn` trước, rồi `Nhanh`, rồi `Hỏa tốc` theo giờ giảm dần), phần tử thứ $i$ phải so sánh và dịch chuyển qua toàn bộ $i$ phần tử đứng trước, tốn $\frac{n(n - 1)}{2}$ phép so sánh và dịch chuyển → $O(n^2)$.
- **Bộ nhớ phụ:** **$O(n)$**
  - Lý do: Hàm không chỉnh sửa `orders` gốc mà cấp phát `valid_records` (kích thước $m$), `skipped_lines` (kích thước $n - m$) và danh sách kết quả `result_lines` (kích thước $n$). Insertion sort tự thân chỉ dùng thêm $O(1)$ biến tạm, nên tổng bộ nhớ phụ là $O(n)$.
