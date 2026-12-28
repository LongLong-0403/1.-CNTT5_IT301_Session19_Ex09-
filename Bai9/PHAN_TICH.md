# Phân tích và thiết kế: tra cứu hàng loạt mã vận đơn

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `is_strictly_sorted(codes)` | `codes: list[str]` — danh sách mã vận đơn cần kiểm tra | `bool`: `True` nếu với mọi `i` từ `0` đến `len(codes) - 2` có `codes[i] < codes[i + 1]`; `False` nếu tồn tại `codes[i] >= codes[i + 1]` | - **Bẫy 2 (sai thứ tự / trùng):** `["GH10047", "GH10021"]` → `False`; `["GH10021", "GH10021"]` → `False`.<br>- **Bẫy 3 (rỗng hoặc 1 phần tử):** `[]` → `True`; `["GH10021"]` → `True`.<br>- **Bẫy 5 (dữ liệu lớn 100.000 mã tăng ngặt):** `True` sau đúng `99.999` phép so sánh. |
| `find_code(codes, code)` | `codes: list[str]` (đã tăng ngặt); `code: str` (mã vận đơn cần tìm, đã chuẩn hóa) | `tuple[int \| None, int]`: `(vị trí, số bước)` nếu tìm thấy, hoặc `(None, số bước)` nếu không có; `số bước` là số lần xét `codes[mid]` (kể cả lần tìm thấy) | - **Bẫy 1 (mã khác kiểu):** hàm nhận `code` đã được `normalize` từ `lookup_report`; nếu gọi trực tiếp với `" gh10021 "` thì không khớp `"GH10021"`.<br>- **Bẫy 3 (rỗng):** `codes = []` → không vào vòng lặp, trả `(None, 0)`.<br>- **Bẫy 4 (biên):** mã đầu → `(0, số bước)`; mã cuối → `(len(codes) - 1, số bước)`; mã nhỏ hơn/lớn hơn mọi mã → `(None, số bước)` đúng theo nhánh dừng của vòng lặp.<br>- **Bẫy 5 (100.000 mã):** tối đa $\lfloor \log_2(100\,000) \rfloor + 1 = 17$ bước. |
| `lookup_report(codes, queries)` | `codes: list[str]` (danh sách mã giao trong ngày); `queries: list[str]` (danh sách mã cần đối soát) | `list[str]`: gồm một dòng cho mỗi phần tử trong `queries` (`"<MÃ>: vị trí <pos>, <bước> bước"` / `"<MÃ>: không có, <bước> bước"` / `"(trống): bỏ qua"`) và một dòng cuối `"Tổng: <số lượt> lượt, <tổng bước nhị phân> bước nhị phân, <tổng bước tuần tự> bước tuần tự"` | - **Bẫy 1 (mã viết khác kiểu):** `" gh10021 "` được chuẩn hóa thành `"GH10021"`, tra khớp và in `"GH10021: vị trí 0, 3 bước"`.<br>- **Bẫy 2 (sai thứ tự / trùng):** trả đúng một dòng `["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]`, không tra bất kỳ mã nào.<br>- **Bẫy 3 (rỗng):** `codes = []` → mọi lượt hợp lệ trả `"<MÃ>: không có, 0 bước"`, dòng tổng cộng `0` bước nhị phân và `0` bước tuần tự; `queries = []` → chỉ trả `["Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự"]`.<br>- **Mã rỗng sau chuẩn hóa (vd `"  "`):** in `"(trống): bỏ qua"`, không tăng số lượt.<br>- **Bẫy 4 & Bẫy 5:** kết quả và số bước chính xác; với `n = 100.000`, `q = 10.000` chạy xong `< 2` giây, mỗi lượt `<= 17` bước. |

## 2. Giải thuật `find_code` và lưu đồ

### Các bước giải thuật

- **B1:** Khởi tạo `left = 0`, `right = len(codes) - 1`, `steps = 0`.
- **B2:** Kiểm tra điều kiện lặp `left <= right`. Nếu sai (đoạn tìm kiếm rỗng), chuyển sang **B7**.
- **B3:** Tính chỉ số giữa `mid = (left + right) // 2` và tăng `steps += 1` (đếm lần xét `codes[mid]`).
- **B4:** So sánh `codes[mid]` với `code`:
  - Nếu `codes[mid] == code`: trả về `(mid, steps)` và kết thúc.
- **B5:** Nếu `codes[mid] < code`: loại nửa trái, gán `left = mid + 1`, quay lại **B2**.
- **B6:** Ngược lại (`codes[mid] > code`): loại nửa phải, gán `right = mid - 1`, quay lại **B2**.
- **B7:** Không tìm thấy mã trong danh sách, trả về `(None, steps)` và kết thúc.

### Lưu đồ

```mermaid
flowchart TD
    A(["Bắt đầu: find_code(codes, code)"]) --> B["left = 0; right = len(codes) - 1; steps = 0"]
    B --> C{"left <= right?"}
    C -- "Sai" --> H(["Trả về (None, steps)"])
    C -- "Đúng" --> D["mid = (left + right) // 2<br/>steps = steps + 1"]
    D --> E{"codes[mid] == code?"}
    E -- "Đúng" --> F(["Trả về (mid, steps)"])
    E -- "Sai" --> G{"codes[mid] < code?"}
    G -- "Đúng" --> I["left = mid + 1"]
    G -- "Sai" --> J["right = mid - 1"]
    I --> C
    J --> C
```

## 3. Chạy tay tra `GH10230`

Danh sách mã kịch bản (`n = 8`, chỉ số từ `0` đến `7`):

`codes = ["GH10021", "GH10047", "GH10052", "GH10088", "GH10113", "GH10160", "GH10194", "GH10230"]`

| Lần lặp | `left` | `right` | `mid` | `codes[mid]` | `steps` | So sánh với `"GH10230"` | Hành động |
|---:|---:|---:|---:|---|---:|---|---|
| 1 | 0 | 7 | 3 | `"GH10088"` | 1 | `"GH10088" < "GH10230"` | `left = 3 + 1 = 4` |
| 2 | 4 | 7 | 5 | `"GH10160"` | 2 | `"GH10160" < "GH10230"` | `left = 5 + 1 = 6` |
| 3 | 6 | 7 | 6 | `"GH10194"` | 3 | `"GH10194" < "GH10230"` | `left = 6 + 1 = 7` |
| 4 | 7 | 7 | 7 | `"GH10230"` | 4 | `"GH10230" == "GH10230"` | Trả về `(7, 4)` |

- **Kết quả:** vị trí `7`, `4` bước nhị phân (tìm tuần tự tương ứng là `7 + 1 = 8` bước).

## 4. Kiểm tra thứ tự một lần hay từng lượt

Với danh sách có $n$ mã và $q$ lượt tra cứu:

- **Cách 1 — Kiểm tra một lần trước khi tra (đã chọn):**
  - Chi phí kiểm tra `is_strictly_sorted(codes)`: $O(n)$ (tối đa $n - 1$ phép so sánh).
  - Chi phí tra $q$ lượt bằng tìm kiếm nhị phân: $O(q \log n)$.
  - **Tổng chi phí:** $O(n + q \log n)$.
  - Với $n = 100.000$, $q = 10.000$:
    - Kiểm tra thứ tự: ~ $100.000$ phép so sánh.
    - Tra nhị phân: ~ $10.000 \times 17 = 170.000$ bước.
    - Tổng: ~ $270.000$ thao tác.
- **Cách 2 — Kiểm tra lại trong từng lượt tra:**
  - Mỗi lượt tra đều gọi `is_strictly_sorted(codes)` tốn $O(n)$ rồi mới tìm nhị phân $O(\log n)$.
  - **Tổng chi phí:** $O(q \cdot (n + \log n)) = O(q \cdot n)$.
  - Với $n = 100.000$, $q = 10.000$:
    - Kiểm tra thứ tự lặp lại $10.000$ lần: ~ $10^{9}$ phép so sánh (gần **1 tỷ** thao tác!).
    - Chậm hơn khoảng **3.700 lần** so với cách 1 và làm mất hoàn toàn lợi thế của tìm kiếm nhị phân.

Vì danh sách `codes` không thay đổi giữa các lượt tra trong cùng một lần đối soát, chỉ cần kiểm tra tăng ngặt **một lần duy nhất** khi nạp. Nếu dữ liệu sai thứ tự hoặc trùng, hàm dừng sớm và báo lỗi ngay để nhân viên nạp lại tệp.

## 5. Bộ dữ liệu thử

Gọi `CODES = ["GH10021", "GH10047", "GH10052", "GH10088", "GH10113", "GH10160", "GH10194", "GH10230"]`.

| STT | Bẫy phủ | Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---:|---|---|---|---|
| 1 | Bẫy 1 (mã viết khác kiểu + khoảng trắng) | `lookup_report(CODES, [" gh10021 ", "GH10021"])` | `["GH10021: vị trí 0, 3 bước", "GH10021: vị trí 0, 3 bước", "Tổng: 2 lượt, 6 bước nhị phân, 2 bước tuần tự"]` | `['GH10021: vị trí 0, 3 bước', 'GH10021: vị trí 0, 3 bước', 'Tổng: 2 lượt, 6 bước nhị phân, 2 bước tuần tự']` |
| 2 | Bẫy 2 (list sai thứ tự) | `lookup_report(["GH10047", "GH10021"], ["GH10021"])` | `["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]` | `['Danh sách mã chưa xếp tăng dần hoặc có mã trùng']` |
| 3 | Bẫy 2 (list có mã trùng) | `lookup_report(["GH10021", "GH10021"], ["GH10021"])` | `["Danh sách mã chưa xếp tăng dần hoặc có mã trùng"]` | `['Danh sách mã chưa xếp tăng dần hoặc có mã trùng']` |
| 4 | Bẫy 3 (list mã rỗng) | `lookup_report([], ["GH10021"])` | `["GH10021: không có, 0 bước", "Tổng: 1 lượt, 0 bước nhị phân, 0 bước tuần tự"]` | `['GH10021: không có, 0 bước', 'Tổng: 1 lượt, 0 bước nhị phân, 0 bước tuần tự']` |
| 5 | Bẫy 3 (list tra cứu rỗng) | `lookup_report(CODES, [])` | `["Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự"]` | `['Tổng: 0 lượt, 0 bước nhị phân, 0 bước tuần tự']` |
| 6 | Bẫy 4 (biên: đầu, cuối, nhỏ hơn mọi mã, lớn hơn mọi mã) | `find_code(CODES, x)` với `x` lần lượt là `"GH10021"`, `"GH10230"`, `"GH00001"`, `"GH99999"` | `(0, 3)`, `(7, 4)`, `(None, 3)`, `(None, 4)` | `(0, 3)`, `(7, 4)`, `(None, 3)`, `(None, 4)` |
| 7 | Bẫy 5 (dữ liệu lớn `n = 100.000`, `q = 10.000`) | `test_100000_ma_10000_luot_trong_2_giay` (seed `19`, 70% mã có trong danh sách) | Hoàn thành `< 2` giây, `10.001` dòng, mọi lượt `<= 17` bước | `0.0468s`, `10001` dòng, bước lớn nhất `17`, tổng `159565` bước nhị phân / `637790088` bước tuần tự |

## 6. Độ phức tạp

- **Thời gian của `lookup_report(codes, queries)`:**
  - Kiểm tra tăng ngặt `is_strictly_sorted(codes)`: $O(n)$.
  - Chuẩn hóa và tra cứu $q$ lượt (mỗi lượt gọi `find_code` mất $O(\log n)$): $O(q \log n)$.
  - **Tổng thời gian:** $O(n + q \log n)$ (trường hợp xấu nhất).
  - Nếu danh sách mã không tăng ngặt, hàm dừng ngay sau bước kiểm tra nên tối đa $O(n)$ (thậm chí sớm hơn khi gặp cặp sai đầu tiên).
- **Bộ nhớ phụ:**
  - `is_strictly_sorted` và `find_code` chỉ dùng vài biến cục bộ: $O(1)$.
  - `lookup_report` lưu `report_lines` có tối đa $q + 1$ dòng: $O(q)$.
- **So sánh tổng bước nhị phân với tuần tự khi $n = 100.000$, $q = 10.000$:**
  - **Ước lượng lý thuyết (trường hợp trung bình với ~70% mã có trong list, ~30% không có):**
    - Tìm kiếm nhị phân: mỗi lượt tối đa $\lfloor \log_2(100\,000) \rfloor + 1 = 17$ bước, trung bình ~ $16$ bước → tổng khoảng $10.000 \times 16 = 160.000$ bước.
    - Tìm kiếm tuần tự: nếu có thì trung bình $n / 2 = 50.000$ bước; nếu không có thì $n = 100.000$ bước → trung bình một lượt là $0.7 \times 50.000 + 0.3 \times 100.000 = 65.000$ bước → tổng khoảng $10.000 \times 65.000 = 650.000.000$ bước.
    - Tỉ lệ tiết kiệm: khoảng **4.000 lần** ít bước hơn.
  - **Kết quả thực nghiệm trên bộ test (`seed = 19`):**
    - Tổng bước nhị phân: `159.565` bước (tối đa `17` bước/lượt).
    - Tổng bước tuần tự: `637.790.088` bước.
    - Thời gian chạy toàn bộ: `0,0468` giây (nhanh gấp ~42 lần so với giới hạn 2 giây).
    - Tỉ lệ thực tế: tìm kiếm tuần tự tốn gấp ~**3.997 lần** số bước so với tìm kiếm nhị phân.
