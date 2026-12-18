"""Thứ tự lấy hàng cho kho Lazada theo mức ưu tiên và giờ đặt."""

LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]
_PRIORITY_MAP = {
    "hỏa tốc": 0,
    "nhanh": 1,
    "tiêu chuẩn": 2,
}


def priority_rank(label):
    """Hạng của mức ưu tiên (0 = Hỏa tốc, 1 = Nhanh, 2 = Tiêu chuẩn), không phân biệt hoa thường và khoảng trắng; sai thì -1."""
    if not isinstance(label, str):
        return -1
    normalized_label = label.strip().lower()
    return _PRIORITY_MAP.get(normalized_label, -1)


def time_to_minutes(text):
    """Đổi "HH:MM" (00:00 đến 23:59) ra số phút từ 0 giờ; sai dạng thì -1."""
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        return -1

    hour_part = text[:2]
    minute_part = text[3:]
    if not (
        hour_part.isascii()
        and hour_part.isdigit()
        and minute_part.isascii()
        and minute_part.isdigit()
    ):
        return -1

    hours = int(hour_part)
    minutes = int(minute_part)
    if 0 <= hours <= 23 and 0 <= minutes <= 59:
        return hours * 60 + minutes
    return -1


def _insertion_sort_records(records):
    """Sắp xếp danh sách bản ghi hợp lệ theo khóa so sánh tăng dần bằng Insertion sort.

    Chọn Insertion sort vì dữ liệu kho gần đúng thứ tự (chỉ vài đơn Hỏa tốc mới thêm ở cuối):
    - Các đơn đã đúng thứ tự ở đầu chỉ cần 1 phép so sánh/đơn -> O(n).
    - Mỗi đơn mới ở cuối chỉ dịch chuyển phần đứng trước nó -> tổng O(n) với số đơn mới nhỏ,
      vượt xa Selection/Bubble sort vốn tốn O(n^2) (~12,5 triệu phép so sánh khi n = 5.003).
    """
    for idx in range(1, len(records)):
        current_item = records[idx]
        current_key = current_item[0]
        scan_pos = idx - 1

        # Dịch sang phải các phần tử có khóa lớn hơn khóa hiện tại
        while scan_pos >= 0 and records[scan_pos][0] > current_key:
            records[scan_pos + 1] = records[scan_pos]
            scan_pos -= 1

        records[scan_pos + 1] = current_item


def dispatch_order(orders):
    """Các dòng thứ tự lấy hàng: đơn hợp lệ đã xếp, rồi các dòng "Bỏ qua ..." theo thứ tự nhận."""
    if not orders:
        return ["Không có đơn"]

    valid_records = []
    skipped_lines = []

    # Bước 1: Lọc và chuẩn hóa đơn (tạo list mới, không sửa list orders đầu vào)
    for order_id, raw_priority, raw_time in orders:
        rank = priority_rank(raw_priority)
        if rank == -1:
            skipped_lines.append(
                f"Bỏ qua {order_id}: mức ưu tiên '{raw_priority}' không hợp lệ"
            )
            continue

        minutes = time_to_minutes(raw_time)
        if minutes == -1:
            skipped_lines.append(f"Bỏ qua {order_id}: giờ '{raw_time}' không hợp lệ")
            continue

        # Khóa tuple (rank, minutes, order_id) gom đủ 3 quy tắc vào một phép so sánh duy nhất
        sort_key = (rank, minutes, order_id)
        formatted_line = f"{order_id} | {LABELS[rank]} | {raw_time}"
        valid_records.append((sort_key, formatted_line))

    # Bước 2: Xếp các đơn hợp lệ bằng Insertion sort tự cài đặt
    _insertion_sort_records(valid_records)

    # Bước 3: Ghép danh sách đơn hợp lệ đã xếp và danh sách đơn bị bỏ qua theo thứ tự nhận
    result_lines = [record[1] for record in valid_records]
    result_lines.extend(skipped_lines)
    return result_lines


if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))
