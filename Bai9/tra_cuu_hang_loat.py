"""Tra cứu hàng loạt mã vận đơn ở bưu cục GHN bằng tìm kiếm nhị phân có đếm bước."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_strictly_sorted(codes):
    """True nếu codes tăng ngặt (đã xếp tăng dần, không có mã trùng)."""
    # Kiểm tra mỗi mã đứng trước phải nhỏ hơn hẳn mã đứng liền sau (không cho phép bằng nhau).
    for i in range(len(codes) - 1):
        if codes[i] >= codes[i + 1]:
            return False
    return True


def find_code(codes, code):
    """Tìm nhị phân code trong codes tăng ngặt; trả (vị trí hoặc None, số lần xét codes[mid])."""
    left = 0
    right = len(codes) - 1
    steps = 0

    while left <= right:
        mid = (left + right) // 2
        # Đếm mỗi lần xét codes[mid], kể cả lần tìm thấy mã.
        steps += 1
        current_code = codes[mid]

        if current_code == code:
            return mid, steps
        if current_code < code:
            left = mid + 1
        else:
            right = mid - 1

    return None, steps


def lookup_report(codes, queries):
    """List dòng báo cáo cho từng lượt tra và một dòng tổng; list mã sai thứ tự trả một dòng thông báo."""
    # Chỉ kiểm tra thứ tự tăng ngặt một lần trước khi tra toàn bộ các mã cần đối soát.
    if not is_strictly_sorted(codes):
        return ["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]

    report_lines = []
    query_count = 0
    total_binary_steps = 0
    total_linear_steps = 0
    total_codes = len(codes)

    for raw_query in queries:
        code = normalize(raw_query)
        if not code:
            report_lines.append("(trống): bỏ qua")
            continue

        query_count += 1
        position, binary_steps = find_code(codes, code)
        total_binary_steps += binary_steps

        if position is not None:
            # Số bước tìm tuần tự tương ứng nếu mã tồn tại là vị trí + 1.
            total_linear_steps += position + 1
            report_lines.append(f"{code}: vị trí {position}, {binary_steps} bước")
        else:
            # Không tìm thấy mã thì tìm tuần tự phải duyệt hết danh sách codes.
            total_linear_steps += total_codes
            report_lines.append(f"{code}: không có, {binary_steps} bước")

    report_lines.append(
        f"Tổng: {query_count} lượt, {total_binary_steps} bước nhị phân, {total_linear_steps} bước tuần tự"
    )
    return report_lines


if __name__ == "__main__":
    codes = ["GH10021", "GH10047", "GH10052", "GH10088", "GH10113", "GH10160", "GH10194", "GH10230"]
    for line in lookup_report(codes, ["GH10088", " gh10021 ", "GH10230", "GH10100", "  "]):
        print(line)
    print(lookup_report(["GH10047", "GH10021", "GH10088"], ["GH10021"]))
    print(lookup_report(["GH10021", "GH10021"], ["GH10021"]))
    print(lookup_report([], ["GH10021"]))
