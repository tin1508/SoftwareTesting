# Báo cáo Bài Tập Thực Hành STLab03

## Thông tin sinh viên
* **MSSV:** 23110156
* **Họ tên:** Nguyễn Minh Hoàng
* **Github:** 

## 1. Bài toán & Unit Test tự động
**EduParking** quản lý bãi giữ xe của trường. Xe vào (check-in), xe ra (check-out) và trả phí theo số giờ gửi. Bãi có sức chứa cố định. Xe nợ phi quá mức hoặc trong danh sách đen không được vào. Giờ vào/ra được truyền vào hàm.

* **12 Requirements**

| REQ ID | Hàm / Phương thức | Luật nghiệp vụ & Expected độc lập | Điểm chưa rõ / Cần lưu ý&nbsp; |
| :--- | :--- | :--- | :--------- |
| **REQ-01** | `is_valid_plate(plate)` | Biển số hợp lệ có đúng dạng `NNL-NNNNN`: 2 chữ số `[0-9]`, 1 chữ cái in hoa `[A-Z]`, 1 dấu gạch nối `-`, 5 chữ số `[0-9]`. | Chưa nêu cách xử lý nếu truyền `None` hoặc kiểu khác `str`; chưa nêu có chấp nhận chữ hoa tiếng Việt có dấu (như `Â`) hay chỉ ASCII `A–Z`. |
| **REQ-02** | `parked_hours(time_in, time_out)` | Làm tròn **lên** theo giờ, tối thiểu `1` giờ; đúng `60` phút tính `1` giờ; `time_out < time_in` báo `ValueError("INVALID_TIME")`. | Trường hợp `time_out == time_in` (0 phút) áp dụng quy tắc "tối thiểu 1 giờ" để trả về `1`. |
| **REQ-03** | `parking_fee("MOTORBIKE", hours)` | `hours < 1` báo lỗi `ValueError("INVALID_HOURS")`. Từ `1–4` giờ: `5.000đ`; từ giờ thứ `5` cộng `2.000đ/giờ`; tối đa `30.000đ`. | Các mốc quan trọng là `1, 4, 5, 16` (`17` là cán mốc số tiền tối đa để gửi xe). Nếu truyền vào số giờ thực kiểu `float`, không đi qua `parked_hours` thì phải làm sao?|
| **REQ-04** | `parking_fee("CAR", hours)`, `check_in` | `1–2` giờ: `20.000đ`; từ giờ thứ `3` cộng `10.000đ/giờ`; tối đa `200.000đ` (chạm trần từ giờ `20`). Loại xe khác báo `ValueError("INVALID_VEHICLE")` cả khi tính phí và khi `check_in`. | Không có điểm chưa rõ; mốc biên quan trọng là `1, 2, 3, 19` (`190.000đ`), `20` (`200.000đ`). |
| **REQ-05** | `occupancy_rate(occupied, capacity)` | Tỉ lệ lấp đầy = `occupied / capacity * 100`. Nếu `capacity <= 0` báo `ValueError("INVALID_CAPACITY")`. | Chưa nêu có cần kiểm tra `occupied < 0` hoặc `occupied > capacity` hay không. |
| **REQ-06** | `can_enter(plate)`, `check_in` | Được vào khi biển số hợp lệ, không trong `blacklist` và nợ **dưới** `100.000đ` (`debt < 100_000`). Ngược lại `can_enter` trả `False`, `check_in` báo `ValueError("NOT_ALLOWED")`. | Nợ đúng bằng `100.000đ` là không đủ điều kiện ("dưới 100.000đ"). |
| **REQ-07** | `check_in(plate, vehicle, time_in)` | Check-in thành công: lưu `(vehicle, time_in)` vào `inside[plate]` và `occupied` tăng `1`. | Cần kiểm tra cả thuộc tính `occupied` lẫn từ điển `inside`. |
| **REQ-08** | `check_in(...)` | Khi `occupied >= capacity`, báo `ValueError("LOT_FULL")`; mọi dữ liệu state (`occupied`, `inside`, `revenue`) giữ nguyên. | Kiểm tra state sau ngoại lệ để chắc chắn `occupied` không bị tăng trước khi kiểm tra đầy bãi. |
| **REQ-09** | `check_in(...)` | Xe đã có trong `inside` mà `check_in` lại báo `ValueError("ALREADY_INSIDE")`; `occupied` và `inside` không đổi. | Phải kiểm tra sau điều kiện bãi đầy; nếu bị tăng `occupied` trước khi ném lỗi sẽ làm hỏng state. |
| **REQ-10** | `check_out(plate, time_out, lost_ticket=False)` | Trả về phí, `occupied` giảm `1`, xóa `plate` khỏi `inside`, cộng dồn phí vào `revenue`. | Cần kiểm tra `revenue` được cộng dồn (`+=`) chứ không bị ghi đè (`=`). |
| **REQ-11** | `check_out(...)` | Xe không có trong `inside` báo `ValueError("NOT_INSIDE")`; state giữ nguyên. | Bao gồm cả trường hợp check-out lần thứ 2 cho cùng một xe. |
| **REQ-12** | `check_out(..., lost_ticket=True)` | Cộng phụ thu `50.000đ` vào **cả phí trả về và `revenue`**; vẫn giảm `occupied` và xóa khỏi `inside`. | Phụ thu mất vé cộng ngoài mức trần phí gửi xe (ví dụ xe máy chạm trần `30.000đ` + `50.000đ` = `80.000đ`). |

**Thứ tự kiểm tra bắt buộc khi `check_in`:**

1. Đủ điều kiện vào (`can_enter` → `NOT_ALLOWED`)
2. Loại xe hợp lệ (`vehicle in PRICE` → `INVALID_VEHICLE`)
3. Bãi còn chỗ (`occupied < capacity` → `LOT_FULL`)
4. Xe chưa ở trong bãi (`plate not in inside` → `ALREADY_INSIDE`)

---

### 1.1 Test Data & Thiết kế 
***Bảng test data cho 12 REQ***
- **Tổng số test case:** `59` (đạt ngưỡng `≥ 36`)
- **Phân loại:** `11 positive` (`≥ 10`), `20 negative` (`≥ 10`), `28 edge` (`≥ 10`)
- **Độ phủ REQ:** `12/12` REQ (mỗi REQ có từ `2` đến `8` test case)
- **Assertion sử dụng:** `equality` (`==`), `boolean` (`assert x` / `assert not x` / `is True` / `is False`), `pytest.approx`, `pytest.raises(..., match=...)`

| REQ | Loại | Input | Expected | Suy ra từ requirement | Assertion |
| :--- | :--- | :--- | :--- | :--- | :--- |
| REQ-01 | positive | `plate="60A-43615"` | `True` | Đúng dạng 2 số, 1 chữ hoa, `-`, 5 số | `boolean` (`assert x`) |
| REQ-01 | negative | `plate=""` | `False` | Chuỗi rỗng không khớp mẫu | `boolean` (`assert not x`) |
| REQ-01 | negative | `plate="60a-43615"` | `False` | Chữ thường không hợp lệ | `boolean` (`assert not x`) |
| REQ-01 | negative | `plate="60A43615"` | `False` | Thiếu dấu gạch nối | `boolean` (`assert not x`) |
| REQ-01 | negative | `plate="6A-43615"` | `False` | Chỉ có 1 chữ số đầu | `boolean` (`assert not x`) |
| REQ-01 | negative | `plate="60A-4361"` | `False` | Chỉ có 4 chữ số cuối | `boolean` (`assert not x`) |
| REQ-01 | edge | `plate="00A-00000"` | `True` | Biên nhỏ nhất hợp lệ | `boolean` (`assert x`) |
| REQ-01 | edge | `plate="99Z-99999"` | `True` | Biên lớn nhất hợp lệ | `boolean` (`assert x`) |
| REQ-02 | positive | `09:00` → `11:30` | `3` | 150 phút làm tròn lên = 3 giờ | `equality` (`==`) |
| REQ-02 | negative | `9:00` → `08:59` | `ValueError("INVALID_TIME")` | Giờ ra trước giờ vào | `pytest.raises` (`match`) |
| REQ-02 | edge | `08:00:00` → `08:00:00` | `1` | 0 phút, tối thiểu 1 giờ | `equality` (`==`) |
| REQ-02 | edge | `08:00:00` → `09:00:00` | `1` | Đúng 60 phút tính 1 giờ | `equality` (`==`) |
| REQ-02 | edge | `08:00:00` → `09:01:00` | `2` | 61 phút làm tròn lên 2 giờ | `equality` (`==`) |
| REQ-02 | edge | `08:00:00` → `09:00:01` | `2` | 60 phút 1 giây làm tròn lên 2 giờ | `equality` (`==`) |
| REQ-03 | positive | `("MOTORBIKE", 5)` | `7_000` | `5.000 + (5 - 4) × 2.000` | `equality` (`==`) |
| REQ-03 | negative | `("MOTORBIKE", 0)` | `ValueError("INVALID_HOURS")` | Số giờ nhỏ hơn 1 | `pytest.raises` (`match`) |
| REQ-03 | negative | `("MOTORBIKE", -1)` | `ValueError("INVALID_HOURS")` | Số giờ âm không hợp lệ | `pytest.raises` (`match`) |
| REQ-03 | edge | `("MOTORBIKE", 1)` | `5_000` | Biên dưới hợp lệ (trong 4 giờ đầu) | `equality` (`==`) |
| REQ-03 | edge | `("MOTORBIKE", 4)` | `5_000` | Mép trên gói đầu 4 giờ | `equality` (`==`) |
| REQ-03 | edge | `("MOTORBIKE", 5)` | `7_000` | Giờ đầu tiên tính thêm `2.000đ` | `equality` (`==`) |
| REQ-03 | edge | `("MOTORBIKE", 16)` | `29_000` | `5.000 + 12 × 2.000`, ngay dưới trần | `equality` (`==`) |
| REQ-03 | edge | `("MOTORBIKE", 17)` | `30_000` | `31.000đ` bị chặn tại trần `30.000đ` | `equality` (`==`) |
| REQ-04 | positive | `("CAR", 5)` | `50_000` | `20.000 + (5 - 2) × 10.000` | `equality` (`==`) |
| REQ-04 | negative | `parking_fee("TRUCK", 2)` | `ValueError("INVALID_VEHICLE")` | Loại xe ngoài `MOTORBIKE`/`CAR` | `pytest.raises` (`match`) |
| REQ-04 | negative | `check_in("55A-52222", "TRUCK", 08:00)` | `ValueError("INVALID_VEHICLE")` | Check-in loại xe không hợp lệ | `pytest.raises` (`match`) |
| REQ-04 | edge | `("CAR", 1)` | `20_000` | Biên dưới hợp lệ (trong 2 giờ đầu) | `equality` (`==`) |
| REQ-04 | edge | `("CAR", 2)` | `20_000` | Mép trên gói đầu 2 giờ | `equality` (`==`) |
| REQ-04 | edge | `("CAR", 3)` | `30_000` | Giờ đầu tiên tính thêm `10.000đ` | `equality` (`==`) |
| REQ-04 | edge | `("CAR", 19)` | `190_000` | `20.000 + 17 × 10.000`, ngay dưới trần | `equality` (`==`) |
| REQ-04 | edge | `("CAR", 20)` | `200_000` | Đạt đúng mức trần `200.000đ` | `equality` (`==`) |
| REQ-04 | edge | `("CAR", 21)` | `200_000` | Vượt trần `210.000đ` bị chặn tại `200.000đ` | `equality` (`==`) |
| REQ-05 | positive | `occupied=1, capacity=3` | `33.3333` | `1 / 3 × 100` (số thực) | `pytest.approx` |
| REQ-05 | negative | `occupied=1, capacity=0` | `ValueError("INVALID_CAPACITY")` | Sức chứa bằng 0 | `pytest.raises` (`match`) |
| REQ-05 | negative | `occupied=1, capacity=-5` | `ValueError("INVALID_CAPACITY")` | Sức chứa âm | `pytest.raises` (`match`) |
| REQ-05 | edge | `occupied=0, capacity=10` | `0.0` | Bãi trống hoàn toàn | `equality` (`==`) |
| REQ-05 | edge | `occupied=10, capacity=10` | `100.0` | Bãi đầy 100% | `equality` (`==`) |
| REQ-06 | positive | `plate="60A-43615"`, sạch, `debt=0` | `can_enter` → `True` | Đủ cả 3 điều kiện vào bãi | `boolean` (`is True`) |
| REQ-06 | negative | `can_enter("60A-43615")`, nằm trong `blacklist` | `False` | Xe trong danh sách đen bị từ chối | `boolean` (`is False`) | 
| REQ-06 | negative | `can_enter("60a-43615")` (sai định dạng) | `False` | Biển số không hợp lệ bị từ chối | `boolean` (`is False`) | 
| REQ-06 | edge | `can_enter("60A-43615")`, `debt=99_999` | `True` | Nợ ngay dưới mức `100.000đ` | `boolean` (`is True`) | 
| REQ-06 | edge | `can_enter("60A-43615")`, `debt=100_000` | `False` | Nợ đúng `100.000đ` (không dưới `100.000đ`) | `boolean` (`is False`) | 
| REQ-06 | edge | `can_enter("60A-43615")`, `debt=100_001` | `False` | Nợ vượt ngưỡng `100.000đ` | `boolean` (`is False`) | 
| REQ-07 | positive | `check_in("60A-43615", "MOTORBIKE", 08:00)` | `occupied=1`, `inside["59A-12345"]=("MOTORBIKE", 08:00)` | Ghi nhận xe máy, số xe tăng 1 | `equality` (`==`) |
| REQ-07 | positive | `check_in("60C-46641", "CAR", 08:00)` | `occupied=1`, `inside["59A-67890"]=("CAR", 08:00)` | Ghi nhận ô tô, số xe tăng 1 | `equality` (`==`) |
| REQ-07 | edge | `cap=2`, `occ=1`, check-in xe 2 | `occupied=2`, `len(inside)=2` | Chiếm đúng chỗ trống cuối cùng | `equality` (`==`) |
| REQ-08 | negative | `cap=2` đã đầy, check-in xe 3 | `ValueError("LOT_FULL")` | Từ chối khi bãi đã đầy | `pytest.raises` (`match`) |
| REQ-08 | negative | Sau lỗi `LOT_FULL` (kiểm state) | `occupied=2`, xe 3 không có trong `inside` | Dữ liệu không đổi khi bãi đầy | `equality` + `boolean` |
| REQ-08 | edge | `cap=1`: xe 1 vào, xe 2 vào | Xe 1 OK (`occ=1`), xe 2 `LOT_FULL` (`occ=1`) | Biên chuyển từ còn chỗ sang đầy | `equality` + `pytest.raises` |
| REQ-09 | negative | Xe `"60A-43615"` check-in lại | `ValueError("ALREADY_INSIDE")` | Xe đang trong bãi không được vào lại | `pytest.raises` (`match`) |
| REQ-09 | negative | Sau lỗi `ALREADY_INSIDE` (kiểm state) | `occupied=1`, giờ vào giữ nguyên `08:00` | Số xe và giờ vào cũ không đổi | `equality` (`==`) |
| REQ-09 | edge | `cap=1` đầy bởi xe A, check-in lại A | `ValueError("LOT_FULL")` | Thứ tự kiểm tra: `LOT_FULL` trước `ALREADY_INSIDE` | `pytest.raises` (`match`) |
| REQ-10 | positive | Xe máy `08:00` → `10:00` (2h) | Trả `5_000`, `occ=0`, xóa `inside`, `rev=5_000` | Tính phí, giảm xe, xóa bãi, ghi doanh thu | `equality` + `boolean` |
| REQ-10 | positive | Đã có `rev=20_000`, ra xe máy 5h | Trả `7_000`, `rev=27_000` | Doanh thu cộng dồn | `equality` (`==`) |
| REQ-10 | edge | Ô tô `08:00` → `10:01` (2h01p → 3h) | Trả `30_000`, `occ=0`, `rev=30_000` | Kết hợp làm tròn lên + tính phí ô tô | `equality` (`==`) |
| REQ-11 | negative | `check_out("59A-99999", 10:00)` chưa vào | `ValueError("NOT_INSIDE")` | Xe không trong bãi không thể check-out | `pytest.raises` (`match`) |
| REQ-11 | negative | Check-out cùng 1 xe lần thứ 2 | `ValueError("NOT_INSIDE")`, `occ=0`, `rev=5_000` | Xe đã xóa khỏi bãi sau lần 1, state giữ nguyên | `pytest.raises` + `equality` |
| REQ-12 | positive | Xe máy 2h, `lost_ticket=True` | Trả `55_000`, `rev=55_000`, `occ=0` | `5.000 + 50.000` cộng cả vào phí & doanh thu | `equality` (`==`) |
| REQ-12 | edge | Xe máy 20h (trần `30.000đ`), mất vé | Trả `80_000`, `rev=80_000` | Phụ thu `50.000đ` cộng ngoài trần `30.000đ` | `equality` (`==`) |
| REQ-12 | edge | Xe máy 2h, `lost_ticket=False` | Trả `5_000`, `rev=5_000` | Truyền tường minh không mất vé | `equality` (`==`) |

---

***Thiết kế cấu trúc Test***
- Mỗi lớp test đều đặt tên theo dạng TestReqNN..., ví dụ: `testReq01Plate`, `TestReq02RoundingHours`,... và hàm test bắt đầu bằng `test_positive_...`, `test_negative_...`, `test_edge_...` để `test_report.py` tự động ánh xạ đủ `12/12` REQ mà không bị `UNMAPPED`.
- Các lớp kiểm thử `ParkingLot` kế thừa từ lớp cha `ParkingLotCase` chứa `setup_method()` (khởi tạo `ParkingLot(capacity=2)` mới trước mỗi test) và `teardown_method()` (dọn `inside` sau mỗi test), bảo đảm không dùng chung biến state giữa các test
- Các bộ dữ liệu cùng cấu trúc (biển số sai, biên giờ gửi, bậc giá xe máy/ô tô, ngưỡng nợ `100.000đ`, sức chứa ≤ 0) được gom bằng `@pytest.mark.parametrize` để tách từng bộ dữ liệu thành một test case độc lập.

---

### 1.2 Unit Test
Bộ unit test tự động cho **EduParking** gồm `59` test case (`11 positive`, `20 negative`, `28 edge`) chia thành 2 tệp:
- `test_functions.py`: kiểm thử `REQ-01` → `REQ-05` (`35` test case cho các hàm thuần).
- `test_parking_lot.py`: kiểm thử `REQ-04` (check-in loại xe) và `REQ-06` → `REQ-12` (`24` test case cho lớp `ParkingLot`).

### 1.3 Test Report
Báo cáo được xuất bằng `test_report.py` ở 2 giai đoạn:
- **`reports/v1`** (chạy trên `parking_app.py` gốc): ghi nhận đầy đủ các định dạng (`junit.xml`, `results.csv`, `report.xlsx`, `dashboard.html`, `pytest_report.html`, `chart.png`), bảng **Traceability** phủ `12/12` REQ (không có `UNMAPPED`), và làm cơ sở lập Defect Report cho các ca `FAIL`.
![alt text](image.png)

## 2. Evidence, Giải thích, Defect, Regression, Mutant
### 2.1 Evidence & giải thích
#### A. Danh mục 12 minh chứng (`E01`–`E12`)
- **`E01` (Môi trường & cấu trúc source):** 
  + **Chuẩn bị môi trường**
  ```python
  %pip -q install pytest pytest-cov pytest-html openpyxl matplotlib pandas

  import os, sys
  from pathlib import Path

  if Path.cwd().name != "stlab03_work":          # chạy lại cell này nhiều lần vẫn an toàn
      Path("stlab03_work").mkdir(exist_ok=True)
      os.chdir("stlab03_work")
  sys.path.insert(0, os.getcwd())
  os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
  print("Python", sys.version.split()[0])
  print("Thư mục làm việc:", Path.cwd().name)
  ```
  + **Cấu trúc source**
  ![alt text](image-1.png)
  + **Phần chi tiết source code sẽ nằm trong file** `STLab03_EduParking.ipynb`
- **`E02` (Bảng test data):** xem mục [Mục 1.1](#11-test-data--thiết-kế)
- **`E03` (Code AAA):** 
  ```python
  def test_positive_check_out_returns_fee_and_updates_state(self):
          #arrange
          self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
          t_out = datetime(2026, 5, 2, 10, 0)
          #act
          fee = self.lot.check_out("60A-43615", t_out)
          #assert
          assert fee == 5_000
          assert self.lot.occupied == 0
          assert "60A-43615" not in self.lot.inside
          assert self.lot.revenue == 5_000
  ```
- **`E04` (4 loại Assertion):** xem chi tiết tại `test_functions.py`
  ```python

  @pytest.mark.parametrize(
      "plate",
      ["", "60a-43615", "60A43615", "6A-43615", "60A-4361"]
  )
  def test_negative_invalid_plate_formats(self, plate):
    assert not is_valid_plate(plate)

  @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
  def test_edge_min_and_max_plate_bounds(self, plate):
    assert is_valid_plate(plate)
  
  def test_positive_two_hours_thirty_minutes_rounds_up_to_three(self):

        t_in = datetime(2026, 5, 2, 9, 0)
        t_out = datetime(2026, 5, 2, 11, 30)

        hours = parked_hours(t_in, t_out)

        assert hours == 3

  def test_negative_time_out_before_time_in(self):
    t_in = datetime(2026, 5, 2, 9, 0)
    t_out = datetime(2026, 5, 2, 8, 59)
    with pytest.raises(ValueError, match="INVALID_TIME"):
      parked_hours(t_in, t_out)
  
  def test_positive_occupancy_rate_float(self):

        occupied, capacity = 1, 3

        rate = occupancy_rate(occupied, capacity)

        assert rate == pytest.approx(33.3333, abs=1e-4)
  ```
- **`E05` (`setup_method` & Test Isolation):** 
  ```python
  class ParkingLotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một ParkingLot mới để bảo đảm isolation."""
    def setup_method(self):
        self.lot = ParkingLot(capacity=2)
        self.t_in = datetime(2026, 5, 2, 8, 0)
    def teardown_method(self):
        self.lot.inside.clear()
  ```
- **`E06` (`@pytest.mark.parametrize`):** 
  ```python
    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 20_000),
            (2, 20_000),
            (3, 30_000),
            (19, 190_000),
            (20, 200_000),
            (21, 200_000),
        ],
    )
    def test_edge_car_tier_and_cap_boundaries(self, hours, expected):
        assert parking_fee("CAR", hours) == expected
  ```
  + Output:
  ```
  test_functions.py::TestReq04CarFeeAndVehicle::test_edge_car_tier_and_cap_boundaries[1-20000] PASSED [ 71%]
  test_functions.py::TestReq04CarFeeAndVehicle::test_edge_car_tier_and_cap_boundaries[2-20000] PASSED [ 74%]
  test_functions.py::TestReq04CarFeeAndVehicle::test_edge_car_tier_and_cap_boundaries[3-30000] PASSED [ 77%]
  test_functions.py::TestReq04CarFeeAndVehicle::test_edge_car_tier_and_cap_boundaries[19-190000] PASSED [ 80%]
  test_functions.py::TestReq04CarFeeAndVehicle::test_edge_car_tier_and_cap_boundaries[20-200000] PASSED [ 82%]
  test_functions.py::TestReq04CarFeeAndVehicle::test_edge_car_tier_and_cap_boundaries[21-200000] PASSED [ 85%]
  ```
- **`E07` (Output pytest lần 1 – v1):** 
  ![alt text](image-2.png)
- **`E08` (Dashboard & Traceability `reports/v1`):** xem chi tiết tại mục [Mục 1.3](#13-test-report)
- **`E09` (Danh sách FAIL & mã nguồn nghi vấn v1):** 
  ```
  failed_v1 = results[results.status != "PASS"][["test_id", "requirement", "type", "test_name"]]
  display(failed_v1.style.hide(axis="index"))
  ```
  ![alt text](image-3.png)
- **`E10` (Regression & So sánh v1–v2), `E11` (Coverage & Kết quả Mutant trên v2):** xem chi tiết tại [Mục 2.2](#22-defect-regression-mutant)
- **`E12` (GitHub Repository & README):** Đã đính kèm trên phần thông tin.

#### B. Trả lời 5 câu hỏi giải thích code

1. **Chọn một test của REQ-03 và giải thích vì sao các giá trị `4, 5, 16, 17` giờ là edge case:**
   Đây là các điểm biên (Boundary Value Analysis): `4` giờ là mép trên gói đầu `5.000đ`; `5` giờ là giờ đầu tiên tính thêm `2.000đ` (`7.000đ`, bắt lỗi sai dấu `<`/`<=`); `16` giờ (`29.000đ`) là giá trị ngay dưới mức trần; `17` giờ (`31.000đ` → chặn còn `30.000đ`) là điểm đầu tiên chạm trần để kiểm tra `min(fee, cap)`.
2. **Vì sao REQ-09 cần hai test riêng: một cho ngoại lệ, một cho `occupied`?**
    Test dùng `pytest.raises(ValueError, match="ALREADY_INSIDE")` chỉ xác nhận hàm có ném ngoại lệ, không kiểm tra state sau lỗi. Trong v1, lệnh `self.occupied += 1` đặt trước câu lệnh kiểm tra `ALREADY_INSIDE`, nên cần test thứ 2 kiểm tra `occupied == 1` và `inside` giữ nguyên để phát hiện lỗi sai state.

3. **`setup_method` trong bài của em chạy bao nhiêu lần? Chứng minh bằng output:**
   Chạy **5 lần** (1 lần ngay trước mỗi test method). Tác dụng: tạo môi trường mới, bảo đảm **test isolation** — mọi thay đổi ở `occupied`, `inside`, `revenue`, `debts`, `blacklist` ở test trước không ảnh hưởng đến test sau.

4. **Hàm `read_results` phân biệt `FAIL` và `BLOCKED` thế nào? Khi nào bài của em có `BLOCKED`?**
    Dựa vào thẻ con trong `junit.xml`: `<failure>` gắn nhãn **`FAIL`** (chạy tới `assert` nhưng sai giá trị kỳ vọng); `<error>` gắn nhãn **`BLOCKED`** (gặp lỗi trước khi đánh giá assertion, như lỗi trong `setup_method`/`teardown_method` hoặc ngoại lệ ngoài dự kiến).

5. **`pass_rate_%` và `req_covered` trong Summary được tính ra sao?**
    `pass_rate_% = round(passed / total * 100, 1)`; `req_covered` đếm số REQ trong `REQUIREMENTS` có ít nhất 1 test ánh xạ trong bảng kết quả chia cho `len(REQUIREMENTS)` (hiển thị dạng `12/12`)

---
   
### 2.2. Defect, regression, mutant

#### A. Defect Report (cho các lỗi của `parking_app.py` v1)

| Trường | `DEF-01` (REQ-02 & REQ-10) | `DEF-02` (REQ-09) | `DEF-03` (REQ-12) |
| :--- | :--- | :--- | :--- |
| **Title** | Sai số giờ khi chẵn giờ (ảnh hưởng cả `check_out`) | Sai `occupied` khi check-in trùng xe | Thiếu phụ thu mất vé trong `revenue` |
| **Trace** | `REQ-02` (`parked_hours`) và ảnh hưởng sang `REQ-10` (`check_out`) | `REQ-09` (`check_in`) | `REQ-12` (`check_out`) |
| **Reproduce** | Gọi `parked_hours(08:00, 09:00)` (60p) hoặc `check_out` đúng 5h | `check_in` cùng biển số `"60A-43615"` 2 lần liên tiếp | `check_in` xe máy 2h rồi `check_out(..., lost_ticket=True)` |
| **Expected vs Actual** | Expected: `1` giờ (và `7_000đ` ở 5h). Actual: `2` giờ (và `9_000đ` ở 5h) | Expected: ném `ALREADY_INSIDE` và `occupied == 1`. Actual: `occupied == 2` | Expected: `fee=55_000`, `revenue=55_000`. Actual: `fee=55_000`, `revenue=5_000` |
| **Root cause** | Dùng `minutes // 60 + 1` thay vì làm tròn lên theo giây | Đặt `self.occupied += 1` trước kiểm tra `if plate in self.inside:` | Đặt `self.revenue += fee` trước `if lost_ticket: fee += LOST_TICKET` |
| **Severity / Priority** | High / High (tính dư tiền khách hàng) | High / High (làm sai sức chứa thực tế) | High / High (thất thoát doanh thu báo cáo) |
| **Fix & Regression** | Dùng `max(1, math.ceil(seconds / 3600))`; chạy lại → `PASS` | Dời `self.occupied += 1` xuống sau `ALREADY_INSIDE`; chạy lại → `PASS` | Dời `self.revenue += fee` xuống sau khối `if lost_ticket:`; chạy lại → `PASS` |

#### B. Bản sửa `parking_app.py` v2 & Bảng so sánh Regression

- **3 điểm sửa trong `parking_app.py` v2:**
  1. `parked_hours`: thay `minutes // 60 + 1` bằng `max(1, math.ceil((time_out - time_in).total_seconds() / 3600))`.
  ```python
  def parked_hours(time_in, time_out):
    if time_out < time_in:
      raise ValueError("INVALID_TIME")
    # minutes = int((time_out - time_in).total_seconds() // 60)
    # return minutes // 60 + 1
    # code sửa
    seconds = (time_out - time_in).total_seconds()
    return max(1, math.ceil(seconds / 3600))
  ```
  2. `check_in`: chuyển `self.occupied += 1` xuống sau `if plate in self.inside: raise ValueError("ALREADY_INSIDE")`.
  ```python
  def check_in(self, plate, vehicle, time_in):
    if not self.can_enter(plate):
        raise ValueError("NOT_ALLOWED")
    if vehicle not in PRICE:
        raise ValueError("INVALID_VEHICLE")
    if self.occupied >= self.capacity:
        raise ValueError("LOT_FULL")
    #self.occupied += 1
    if plate in self.inside:
      raise ValueError("ALREADY_INSIDE")
    #code sửa
    self.occupied += 1
    self.inside[plate] = (vehicle, time_in)
  ```
  3. `check_out`: chuyển `self.revenue += fee` xuống sau `if lost_ticket: fee += LOST_TICKET`.
  ```python
  def check_out(self, plate, time_out, lost_ticket=False):
    if plate not in self.inside:
        raise ValueError("NOT_INSIDE")
    vehicle, time_in = self.inside[plate]
    fee = parking_fee(vehicle, parked_hours(time_in, time_out))
    #self.revenue += fee
    if lost_ticket:
        fee += LOST_TICKET
    #code sửa
    self.revenue += fee
    del self.inside[plate]
    self.occupied -= 1
    return fee
  ```


- **So sánh v1 – v2:** 
  **EduParking V1**
  ![alt text](image.png)

  **EduParking V2**
  ![alt text](image-4.png)

#### C. Kiểm thử đột biến (Mutant Testing trên bản v2)

| Mutant ID | Mô tả đột biến trên `parking_app_v2.py` | Kết quả | Test phát hiện (`Killed by`) & Phân tích |
| :--- | :--- | :--- | :--- |
| **M1** | Bỏ mức trần xe máy: `return min(fee, cap)` → `return fee` | **KILLED** | `TestReq03MotorbikeFee` (mốc `17` giờ: `31.000 != 30.000`) và `TestReq12LostTicket` (`81.000 != 80.000`) phát hiện ngay. |
| **M2** | Đổi ngưỡng nợ: `<= DEBT_LIMIT` → `< DEBT_LIMIT` | **KILLED** | `TestReq06CanEnter::test_edge_debt_around_100000_limit[100000-False]` bắt được ngay biên `100.000đ`. |
| **M3** | Đổi điều kiện giờ gói đầu: `max(0, hours - base_hours)` → `hours` | **KILLED** | Hàng loạt test tính phí ở `TestReq03` và `TestReq04` (như `1h`, `4h`, `6h`) đều `FAIL` → mutant bị tiêu diệt. |
| **M4** | Bỏ phụ thu mất vé: `fee += LOST_TICKET` → `fee += 0` | **KILLED** | `TestReq12LostTicket` kiểm tra cả `fee` trả về lẫn `self.lot.revenue` nên phát hiện ngay thiếu `50.000đ` (`5.000 != 55.000`). |

![alt text](image-5.png)

   $\rightarrow$ ***Kết luận:*** `4/4` mutant bị tiêu diệt — Mutation Score `100%`

---

## 3. Problem solving
### 3.1 Miễn phí 15 phút đầu
Trường muốn xe gửi không quá 15 phút được miễn phí. Nêu các giá trị biên mới, REQ bị ảnh hưởng và thứ tự xử lý với mức trần.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** Nghiệp vụ mới cho phép xe gửi `≤ 15` phút được miễn phí (`0đ`). Rủi ro lớn nhất là `parked_hours` hiện tại làm tròn lên tối thiểu `1` giờ nên không phân biệt được `15` phút với `16` phút; nếu `parked_hours` trả về `0` giờ thì `parking_fee` sẽ báo `ValueError("INVALID_HOURS")` (do quy tắc cũ `hours < 1`). Ngoài ra, cần làm rõ thứ tự xử lý với **mức trần** và **phụ thu mất vé**: mức trần (`30.000đ` / `200.000đ`) chỉ áp dụng cho phí gửi theo giờ (từ `16` phút trở lên, không ảnh hưởng mốc `0đ`), nhưng nếu xe gửi `≤ 15` phút mà **mất vé** thì vẫn phải thu `50.000đ` (`0 + 50.000`, tính ngoài mức trần) hay miễn luôn.
- **Hàm chịu ảnh hưởng:** `parked_hours`, `parking_fee`, `check_out`.
- **Thay đổi dự kiến:**
  - Các giá trị biên mới cần kiểm thử: `0` phút, `15` phút (`900` giây → `0` giờ / `0đ`), `15` phút `1` giây (`901` giây → `1` giờ / `5.000đ` hoặc `20.000đ`), `60` phút (`1` giờ), `61` phút (`2` giờ).
  - Các REQ bị ảnh hưởng: `REQ-02` (thêm mốc `0` giờ khi `≤ 15` phút), `REQ-03` & `REQ-04` (chấp nhận `hours == 0` trả về `0đ`, chỉ báo `INVALID_HOURS` khi `hours < 0`), `REQ-10` & `REQ-12` (tính phí `check_out` khi `0đ` và khi mất vé ở `≤ 15` phút).
  - Thứ tự xử lý trong `check_out`: tính `hours = parked_hours(...)` → tính `fee = parking_fee(vehicle, hours)` (áp dụng `min(fee, cap)` bên trong `parking_fee`) → cuối cùng mới xét `if lost_ticket: fee += LOST_TICKET` rồi cộng vào `revenue`.
- **Test case đề xuất:**
  1. `test_free_under_or_equal_15_minutes`: Xe máy vào `08:00:00`, ra `08:15:00` (đúng `15` phút, không mất vé).
  2. `test_over_15_minutes_by_1_second`: Xe máy vào `08:00:00`, ra `08:00:00` + `15 phút 1 giây` (`08:15:01`).
  3. `test_free_15_minutes_with_lost_ticket`: Xe máy gửi `10` phút nhưng `lost_ticket=True`.
- **Expected / Evidence:**
  - Case 1: `parked_hours == 0`, `check_out == 0`, `occupied == 0`, `revenue` giữ nguyên.
  - Case 2: `parked_hours == 1`, `check_out == 5_000`, `revenue == 5_000`.
  - Case 3: `check_out == 50_000`, `revenue == 50_000`.
### 3.2. Biển số gõ chữ thường
Nhân viên gõ “59a-12345” khi xe vào và “59A-12345” khi xe ra. Requirement đã nói rõ chưa? Nêu câu hỏi cho BA/PO và test cho từng quyết định.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** `REQ-01` chỉ nêu *"Biển số đúng dạng `NNL-NNNNN` (2 số, 1 chữ hoa, gạch nối, 5 số)"* nhưng **chưa nói rõ** hệ thống phải từ chối chữ thường hay tự động chuẩn hóa thành chữ hoa. Hiện tại, `is_valid_plate("59a-12345")` trả về `False` nên `check_in` sẽ báo `NOT_ALLOWED`. Nếu chỉ sửa cho `can_enter` chấp nhận chữ thường mà không chuẩn hóa khóa lưu trong `self.inside`, thì `check_in("59a-12345")` và `check_out("59A-12345")` sẽ không khớp khóa từ điển (vì Python phân biệt hoa/thường), dẫn tới lỗi `NOT_INSIDE`.
- **Hàm chịu ảnh hưởng:** `is_valid_plate`, `can_enter`, `check_in`, `check_out`.
- **Thay đổi dự kiến & Câu hỏi cho BA/PO:**
  - *Câu hỏi cho BA/PO:* (1) Khi nhân viên nhập `"59a-12345"`, hệ thống cần **báo lỗi bắt nhập lại** hay **tự động chuẩn hóa** sang `"59A-12345"`? (2) Có cần `.strip()` khoảng trắng hai đầu không, và việc đối chiếu `blacklist` / `debts` / `inside` có chuẩn hóa đồng bộ không?
  - *Hướng xử lý:* Nếu **Quyết định A (Strict — từ chối chữ thường)** → giữ nguyên `is_valid_plate`. Nếu **Quyết định B (Normalize — tự động viết hoa)** → chuẩn hóa `plate = plate.strip().upper()` ở `is_valid_plate`, `can_enter`, `check_in`, `check_out`.
- **Test case đề xuất:**
  1. *Cho Quyết định A (Strict):* `is_valid_plate("59a-12345")` và `check_in("59a-12345", "MOTORBIKE", t_in)`.
  2. *Cho Quyết định B (Normalize):* `check_in("59a-12345", "MOTORBIKE", t_in)` sau đó `check_out("59A-12345", t_out)`.
- **Expected / Evidence:**
  - Quyết định A: `is_valid_plate("59a-12345") is False`; `check_in` ném `ValueError("NOT_ALLOWED")`, `occupied == 0`.
  - Quyết định B: `check_in` lưu `"59A-12345"` vào `inside` (`occupied == 1`); `check_out("59A-12345", t_out)` trả về phí hợp lệ, `occupied == 0`, không báo `NOT_INSIDE`.
### 3.3. Check-out với giờ ra sai
Đồng hồ máy lệch nên giờ ra nhỏ hơn giờ vào, parked_hours báo INVALID_TIME. Khi đó xe, số xe và doanh thu phải thế nào? Thiết kế test kiểm state.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.
**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** Khi đồng hồ bị lệch làm `time_out < time_in`, `parked_hours` ném `ValueError("INVALID_TIME")`. Rủi ro là nếu `check_out` đã lỡ cập nhật state (`del self.inside[plate]`, `self.occupied -= 1`, hoặc `self.revenue += ...`) trước khi tính giờ/phí, hệ thống sẽ bị **mất dấu xe đang đỗ**, lệch `occupied` và sai doanh thu dù giao dịch check-out thất bại.
- **Hàm chịu ảnh hưởng:** `parked_hours`, `ParkingLot.check_out`.
- **Thay đổi dự kiến:** Kiểm tra thứ tự thực thi trong `check_out`: phải gọi `parked_hours(time_in, time_out)` và `parking_fee(...)` **trước** khi thực hiện bất kỳ thao tác thay đổi state nào (`self.revenue += fee`, `del self.inside[plate]`, `self.occupied -= 1`). Khi `INVALID_TIME` xảy ra, xe vẫn nằm trong bãi, `occupied` và `revenue` giữ nguyên như trước khi gọi `check_out`.
- **Test case đề xuất (kiểm tra state):**
  1. `test_check_out_invalid_time_raises`: Check-in `"60A-43615"` lúc `08:00`, gọi `check_out("60A-43615", 07:59)` → bắt `ValueError("INVALID_TIME")`.
  2. `test_check_out_invalid_time_keeps_state_unchanged`: Đặt `lot.revenue = 10_000`, check-in `"60A-43615"` lúc `08:00`, gọi `check_out("60A-43615", 07:59)` trong khối `pytest.raises(ValueError)`, sau đó kiểm tra toàn bộ state (`occupied`, `inside`, `revenue`).
- **Expected / Evidence:**
  - Case 1: Ném đúng `ValueError` khớp `"INVALID_TIME"`.
  - Case 2: Sau ngoại lệ, `lot.occupied == 1`, `"60A-43615" in lot.inside` (giờ vào vẫn là `08:00`), và `lot.revenue == 10_000` (không đổi).
### 3.4. Test phụ thuộc thứ tự
Bộ test xanh trên máy A, đỏ trên máy B vì thứ tự chạy khác nhau. Nêu cách tìm test gây ảnh hưởng và cách sửa.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** Bộ test chạy xanh trên máy A nhưng đỏ trên máy B khi thứ tự thu thập file/hàm khác nhau chứng tỏ các test **vi phạm tính cô lập (Test Isolation)** — dùng chung một biến `ParkingLot` (hoặc biến toàn cục `blacklist`/`debts`/`inside`) giữa nhiều hàm test. Test chạy trước làm thay đổi `occupied` hoặc `revenue`, khiến test chạy sau nhận sai trạng thái ban đầu.
- **Hàm chịu ảnh hưởng:** Toàn bộ các lớp/hàm test trong `test_parking_lot.py` (không phải lỗi ở `parking_app.py`).
- **Thay đổi dự kiến:**
  - *Cách tìm test gây ảnh hưởng:* Chạy lẻ từng test (`pytest file.py::test_name` — nếu chạy lẻ `PASS` mà chạy chung `FAIL` thì chắc chắn bị dính state); chạy đảo thứ tự hoặc ngẫu nhiên (plugin `pytest-random-order` / đổi thứ tự hàm); dùng phương pháp chia đôi tập test để khoanh vùng đúng test làm bẩn state.
  - *Cách sửa:* Xóa toàn bộ biến `ParkingLot` toàn cục dùng chung; gom test vào lớp kế thừa `ParkingLotCase` có `setup_method()` khởi tạo `self.lot = ParkingLot(capacity=2)` mới trước mỗi test và `teardown_method()` dọn sạch dữ liệu.
- **Test case đề xuất:**
  1. `test_a_fills_lot`: Khởi tạo qua `setup_method`, check-in `2` xe làm đầy bãi (`occupied == 2`).
  2. `test_b_fresh_lot_allows_check_in`: Chạy ngay sau `test_a` (và chạy thử theo thứ tự ngược `test_b` trước `test_a`).
- **Expected / Evidence:** Cả hai thứ tự chạy (xuôi và ngược) và chạy lẻ từng test đều đạt **`PASS`** (`test_b` luôn thấy `self.lot.occupied == 0` trước khi check-in).

### 3.5. Đổi giá giữ xe
CAR đổi thành 25.000đ cho 2 giờ đầu, trần 250.000đ. Nêu change impact: REQ, test data, code, phạm vi regression.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** Khi bảng giá ô tô thay đổi (`25.000đ` cho `2` giờ đầu, trần `250.000đ`, vẫn thêm `10.000đ/giờ` từ giờ thứ 3), toàn bộ các điểm biên (BVA) cũ của `CAR` bị lệch (`20.000đ` không còn đúng, trần mới chạm ở giờ thứ `25` thay vì giờ thứ `20`). Rủi ro là sửa nhầm hằng số dùng chung hoặc ảnh hưởng sang giá `MOTORBIKE`, hoặc test cũ không được cập nhật đồng bộ.
- **Hàm chịu ảnh hưởng:** Hằng số `PRICE["CAR"]`, `parking_fee`, `ParkingLot.check_out`.
- **Thay đổi dự kiến (Change Impact):**
  - *Requirement:* Cập nhật `REQ-04` (`CAR: 25.000đ cho 2 giờ đầu, thêm 10.000đ/giờ, tối đa 250.000đ`).
  - *Code:* Sửa `PRICE["CAR"] = (25_000, 2, 10_000, 250_000)`.
  - *Test data:* Cập nhật các mốc biên mới cho `CAR`: `1h=25.000`, `2h=25.000`, `3h=35.000`, `24h=245.000` (ngay dưới trần), `25h=255.000 → 250.000` (chạm trần).
  - *Phạm vi Regression:* Chạy lại **toàn bộ** `test_functions.py` và `test_parking_lot.py` (cả `REQ-03` của `MOTORBIKE`, `REQ-10` doanh thu `check_out`, `REQ-12` mất vé ô tô) để chắc chắn không có tác dụng phụ.
- **Test case đề xuất:**
  1. `test_car_new_base_and_extra_tier`: Kiểm tra `parking_fee("CAR", 2)` và `parking_fee("CAR", 3)`.
  2. `test_car_new_cap_boundaries`: Kiểm tra `parking_fee("CAR", 24)` và `parking_fee("CAR", 25)`.
  3. *(Regression)* `test_motorbike_unchanged`: `parking_fee("MOTORBIKE", 4) == 5_000`, `parking_fee("MOTORBIKE", 17) == 30_000`.
- **Expected / Evidence:** `2h → 25_000`, `3h → 35_000`, `24h → 245_000`, `25h → 250_000`; toàn bộ các test `MOTORBIKE` giữ nguyên kết quả `PASS`.

### 3.6. Gửi xe qua đêm nhiều ngày
Requirement nói mức trần nhưng không nói trần tính theo lượt hay theo ngày. Nêu câu hỏi cho BA/PO và test cho từng cách hiểu.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** `REQ-03` và `REQ-04` chỉ ghi *"tối đa 30.000đ / 200.000đ"* mà **không nói rõ mức trần này tính theo cả lượt gửi hay tính lại theo từng ngày** (hoặc mỗi chu kỳ 24 giờ). Nếu khách gửi xe máy `3` ngày (`72` giờ) mà tính theo lượt chỉ mất `30.000đ` thì bãi bị thất thu nặng; ngược lại nếu tính theo ngày (`3 × 30.000 = 90.000đ`) mà code hiện tại đang dùng `min(fee, cap)` theo lượt thì sai nghiệp vụ.
- **Hàm chịu ảnh hưởng:** `parked_hours`, `parking_fee`, `ParkingLot.check_out`.
- **Thay đổi dự kiến & Câu hỏi cho BA/PO:**
  - *Câu hỏi cho BA/PO:* Mức trần `30.000đ` (xe máy) / `200.000đ` (ô tô) áp dụng **cho 1 lượt gửi bất kể bao nhiêu ngày**, hay áp dụng **theo từng block 24 giờ** (`(hours // 24)` ngày + phần giờ dư), hay **theo ngày lịch** (qua `00:00` tính sang ngày mới)?
  - *Cách xử lý:* Tách test theo đúng quyết định chốt của BA/PO; hàm `parked_hours` luôn trừ 2 đối tượng `datetime` đầy đủ để không bị âm giờ khi qua nửa đêm.
- **Test case đề xuất (cho từng cách hiểu):**
  1. *Cách hiểu 1 (Trần theo lượt):* Xe máy vào `2026-03-01 22:00`, ra `2026-03-03 22:00` (`48` giờ).
  2. *Cách hiểu 2 (Trần theo block 24h):* Xe máy vào `2026-03-01 22:00`, ra `2026-03-03 22:00` (`48` giờ = `2` block 24h).
  3. *Test qua đêm 1 lượt (`8` giờ):* Vào `2026-03-01 22:00`, ra `2026-03-02 06:00` (`8` giờ).
- **Expected / Evidence:**
  - Cách hiểu 1: `parked_hours == 48`, `check_out == 30_000`.
  - Cách hiểu 2: `parked_hours == 48`, `check_out == 60_000` (`2 × 30_000đ`).
  - Qua đêm 8 giờ: `parked_hours == 8`, xe máy trả `13_000` (`5.000 + 4×2.000`, chứng minh phép trừ `datetime` qua nửa đêm không bị âm).
### 3.7. Report 100% PASS nhưng thiếu REQ
Report ghi pass rate 100%, req_covered 9/12. Có được kết luận sẵn sàng phát hành không? Đề xuất tiêu chí.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** Tuy `pass_rate = 100%`, nhưng `req_covered = 9/12` nghĩa là vẫn còn **`3` requirement chưa hề có test kiểm tra** (hoặc lớp test đặt sai quy ước tên `TestReqNN` nên bị `test_report.py` gắn nhãn `UNMAPPED`). Nếu phát hành ngay, các lỗi nằm ở `3` REQ chưa phủ (ví dụ `REQ-09` sai `occupied` hoặc `REQ-12` thiếu phụ thu `revenue`) sẽ lọt thẳng ra môi trường thật. **Kết luận: KHÔNG được phép phát hành.**
- **Hàm / Thành phần chịu ảnh hưởng:** Bộ test (`test_functions.py`, `test_parking_lot.py`) và bảng Traceability trong `test_report.py`.
- **Thay đổi dự kiến (Đề xuất tiêu chí phát hành — Release Criteria):**
  1. `req_covered` phải đạt **`12/12` (100% REQ)**, mỗi REQ có tối thiểu `2` test case và **`0` dòng `UNMAPPED`**.
  2. `pass_rate` đạt **`100%`** (`FAIL = 0`, `BLOCKED = 0`).
  3. Độ phủ mã nguồn: **Line coverage ≥ 95%**, **Branch coverage ≥ 90%**.
  4. Chất lượng assertion: **Mutation score đạt ngưỡng** (tiêu diệt được toàn bộ mutant trọng yếu).
- **Test case / Kiểm tra đề xuất:**
  1. Rà cột `requirement` trong `test_execution.csv` và bảng `trace` để tìm `3` REQ đang ghi `NOT TESTED` (hoặc test bị `UNMAPPED`).
  2. Bổ sung tối thiểu `2` test (`positive`/`negative`/`edge`) với đúng tên lớp `TestReqNN...` cho từng REQ còn thiếu (ví dụ bổ sung `TestReq08LotFull`, `TestReq11NotInside`, `TestReq12LostTicket`).
- **Expected / Evidence:** Sau khi bổ sung và chạy lại `build_report`, bảng Summary hiển thị `req_covered = 12/12`, `pass_rate_% = 100.0`, không còn dòng `NOT TESTED` hay `UNMAPPED`.

### 3.8. Coverage 100% vẫn lọt lỗi
Nhóm bạn có line coverage 100% nhưng mutant “bỏ mức trần” vẫn sống. Giải thích và bổ sung test.
Yêu cầu: phân tích nguyên nhân/risk → hàm chịu ảnh hưởng → thay đổi dự kiến → ít nhất 2 test case → expected/evidence.

**Trả lời:**
- **Phân tích nguyên nhân / Rủi ro:** Line coverage `100%` chỉ chứng minh dòng `return min(fee, cap)` **đã được CPU chạy qua**, nhưng **không chứng minh nhánh `fee > cap` đã được kiểm tra giá trị đúng**. Nguyên nhân là tất cả test case hiện tại đều dùng số giờ chưa vượt trần (ví dụ xe máy `≤ 16` giờ, ô tô `≤ 19` giờ), nên `min(fee, cap)` luôn trả về `fee` giống hệt bản mutant `return fee`. Vì vậy mutant không bị phát hiện (`SURVIVED`).
- **Hàm chịu ảnh hưởng:** `parking_fee` (trong `parking_app.py`) và `test_functions.py` (`TestReq03MotorbikeFee`, `TestReq04CarFeeAndVehicle`).
- **Thay đổi dự kiến:** Bổ sung ngay các test case biên vượt trần (`hours ≥ 17` với `MOTORBIKE` và `hours ≥ 20` với `CAR`) kèm `assert` so sánh chính xác với mức trần (`30_000` và `200_000`), sau đó chạy lại kiểm thử đột biến (Mutation Testing) để xác minh mutant bị tiêu diệt.
- **Test case đề xuất:**
  1. `test_motorbike_exceeds_cap`: `parking_fee("MOTORBIKE", 17)` và `parking_fee("MOTORBIKE", 20)`.
  2. `test_car_exceeds_cap`: `parking_fee("CAR", 20)` và `parking_fee("CAR", 25)`.
- **Expected / Evidence:**
  - Case 1: `assert parking_fee("MOTORBIKE", 17) == 30_000` (trên mutant `return fee` sẽ ra `31_000 != 30_000` → **`FAIL` / `KILLED`**).
  - Case 2: `assert parking_fee("CAR", 25) == 200_000` (trên mutant `return fee` sẽ ra `250_000 != 200_000` → **`FAIL` / `KILLED`**).


## 4. Interview & code review
### 4.1. Trả lời 20 câu hỏi Interview (liên hệ EduParking)

1. **Test Pyramid gồm những tầng nào? Vì sao unit test nên nhiều nhất?**
   - Gồm 3 tầng từ đáy lên đỉnh: **Unit Test** (đáy) → **Integration / API / Service Test** (giữa) → **UI / E2E Test** (đỉnh).
   - Unit test nên nhiều nhất vì chạy cực nhanh (vài mili-giây, chỉ trên bộ nhớ), chi phí viết và bảo trì thấp, và khoanh vùng lỗi chính xác tới từng hàm (ví dụ phát hiện ngay lỗi làm tròn ở `parked_hours` mà không cần dựng giao diện hay cơ sở dữ liệu).

2. **Ice-cream Cone là gì và gây hậu quả gì?**
   - **Ice-cream Cone** (hình cây kem ngược) là mô hình kiểm thử phản mẫu: rất ít Unit Test ở đáy nhưng lại dồn quá nhiều Manual Test và UI/E2E Test ở đỉnh.
   - **Hậu quả:** Bộ test chạy rất chậm, dễ vỡ (*flaky*) mỗi khi giao diện đổi nhẹ, tốn kém công sức bảo trì và khi lỗi xảy ra rất khó truy ngược về đúng dòng code gây lỗi.

3. **Unit test khác API test và UI test thế nào? Lấy ví dụ EduParking.**
   - **Unit test:** Kiểm tra một hàm/phương thức cô lập trong code. *Ví dụ:* Gọi trực tiếp `parking_fee("MOTORBIKE", 6) == 9_000`.
   - **API test:** Kiểm tra endpoint HTTP, status code và JSON trả về giữa các module. *Ví dụ:* Gửi `POST /api/check-in` với `{"plate": "60A-43615", "vehicle": "CAR"}` và kiểm tra mã `200 OK` hoặc `400 LOT_FULL`.
   - **UI test:** Mô phỏng thao tác người dùng thật trên màn hình. *Ví dụ:* Mở web EduParking, gõ biển số vào ô nhập, bấm nút *Check-in* và kiểm tra thông báo hiển thị trên màn hình.

4. **Arrange–Act–Assert là gì? Vì sao một test chỉ nên có một Act?**
   - **AAA** chia một hàm test thành 3 bước rõ ràng: **Arrange** (chuẩn bị dữ liệu/trạng thái) → **Act** (gọi duy nhất hàm/phương thức cần kiểm) → **Assert** (kiểm tra kết quả).
   - Một test chỉ nên có **1 Act** để khi `FAIL` biết ngay hành động nào gây lỗi và tránh việc nhiều thao tác xen kẽ làm thay đổi state ngoài ý muốn (nếu kiểm tra quy trình nhiều bước như `check_in` rồi `check_out`, phần `check_in` chỉ đóng vai trò *Arrange* cho hành động *Act* là `check_out`).

5. **Thế nào là tên test tốt? Sửa tên `test1`, `test_ok`.**
   - Tên test tốt phải nói rõ: **hàm/tình huống kiểm thử + điều kiện đầu vào + kết quả kỳ vọng**, giúp đọc báo cáo `pytest` biết ngay ca nào lỗi mà không cần mở file code. (Trong bài dùng chuẩn `test_<loại>_<ngữ_cảnh>_<kết_quả>`.)
   - **Sửa tên:**
     - `test1` → `test_positive_six_hours_motorbike_fee_9000`
     - `test_ok` → `test_positive_valid_clean_plate_can_enter`

6. **Assertion FAIL thì các dòng sau trong cùng test có chạy không?**
   - **Không.** Khi `assert` sai, Python ném ngay ngoại lệ `AssertionError` và thoát khỏi hàm test tại dòng đó; các dòng `assert` phía sau sẽ không được thực thi (tuy nhiên `teardown_method` vẫn chạy để dọn dẹp). Vì vậy không nên nhồi quá nhiều kịch bản độc lập vào chung một hàm test.

7. **Vì sao không so sánh `float` bằng `==`? Tiền nên dùng kiểu gì?**
   - Số thực dấu phẩy động (`float`) bị sai số biểu diễn nhị phân chuẩn IEEE 754 (ví dụ `0.1 + 0.2 == 0.30000000000000004` hay `1 / 3 * 100`), nên dùng `==` dễ gây `FAIL` giả — phải dùng `pytest.approx` như ở `occupancy_rate(1, 3)`.
   - **Tiền tệ** tuyệt đối không dùng `float`: nên dùng **`int`** theo đơn vị nhỏ nhất (như EduParking dùng `5_000`, `20_000` đồng) hoặc **`decimal.Decimal`** khi có số thập phân (như USD/EUR).

8. **`pytest.raises` có `match` khác gì không có `match`?**
   - Không có `match`: Chỉ kiểm tra hàm **có ném đúng lớp ngoại lệ** (ví dụ `ValueError`), nên nếu `check_in` ném nhầm `ValueError("LOT_FULL")` thay vì `ValueError("ALREADY_INSIDE")`, test vẫn `PASS` sai.
   - Có `match="ALREADY_INSIDE"`: Kiểm tra thêm **nội dung thông điệp lỗi** bằng regex, bảo đảm đúng mã lỗi nghiệp vụ theo requirement.

9. **`assert x is True` khác `assert x` thế nào?**
   - `assert x` chỉ kiểm tra tính *truthy* (trong Python, `1`, `"True"`, `[0]` đều vượt qua `assert x`).
   - `assert x is True` kiểm tra **đúng đối tượng `bool` `True`**, giúp bắt lỗi nếu hàm `can_enter` trả về nhầm kiểu (ví dụ trả về `1` hoặc chuỗi thay vì `True`).

10. **Setup và teardown chạy khi nào? Teardown có chạy khi test FAIL không?**
    - `setup_method` tự động chạy **ngay trước mỗi test method**; `teardown_method` tự động chạy **ngay sau mỗi test method**.
    - **Có:** `teardown_method` **vẫn luôn chạy kể cả khi test bị `FAIL`**, bảo đảm dọn sạch dữ liệu (như `self.lot.inside.clear()`) để không ảnh hưởng test kế tiếp (chỉ không chạy nếu bản thân `setup_method` bị lỗi).

11. **Test isolation là gì? Dấu hiệu mất isolation?**
    - **Test isolation** là việc mỗi test chạy hoàn toàn độc lập với state sạch riêng, không phụ thuộc kết quả hay thứ tự của test khác.
    - **Dấu hiệu mất isolation:** Test chạy riêng lẻ từng hàm thì `PASS`, nhưng chạy cả file lại `FAIL`; hoặc chạy trên máy A xanh nhưng đổi thứ tự thu thập test trên máy B lại đỏ (do dùng chung biến `ParkingLot` toàn cục).

12. **`parametrize` khác vòng lặp `for` trong test ở điểm nào?**
    - `@pytest.mark.parametrize` tách mỗi bộ dữ liệu thành **1 test case riêng** trong báo cáo (`test_...[1-5000]`, `test_...[4-5000]`,...), chạy lại `setup_method` cho từng bộ và nếu bộ đầu `FAIL` thì các bộ sau **vẫn tiếp tục chạy**.
    - Vòng lặp `for` trong 1 hàm test chỉ tính là **1 test case**, dùng chung `setup_method` và dừng ngay ở lần lặp `FAIL` đầu tiên, che khuất lỗi của các dữ liệu phía sau.

13. **Phân biệt positive, negative, edge với `parking_fee`.**
    - **Positive:** Đầu vào hợp lệ thông thường, đúng quy trình chính. *Ví dụ:* `parking_fee("MOTORBIKE", 6) == 9_000`.
    - **Negative:** Đầu vào sai hoặc vi phạm ràng buộc, phải báo lỗi. *Ví dụ:* `parking_fee("TRUCK", 2)` → `INVALID_VEHICLE`; `parking_fee("MOTORBIKE", 0)` → `INVALID_HOURS`.
    - **Edge:** Các giá trị tại ranh giới chuyển bậc hoặc mức trần. *Ví dụ:* Xe máy `1, 4, 5, 16, 17` giờ; ô tô `1, 2, 3, 19, 20` giờ.

14. **Boundary Value Analysis và Equivalence Partitioning giúp viết unit test ra sao?**
    - **Equivalence Partitioning (EP)** chia miền đầu vào thành các nhóm có hành vi giống nhau (như xe máy: `<1`, `1–4`, `5–16`, `≥17`), mỗi nhóm chỉ cần lấy 1 đại diện để không viết test dư thừa.
    - **Boundary Value Analysis (BVA)** tập trung đánh đúng các điểm mép giữa các nhóm (`4/5h`, `16/17h`, `59/60/61` phút, `99_999/100_000`đ) — nơi lập trình viên dễ sai toán tử `<` với `<=` hoặc lệch `1` đơn vị.

15. **Vì sao phải kiểm tra state khi thao tác bị từ chối?**
    - Vì một hàm có thể ném đúng ngoại lệ yêu cầu nhưng lại **lỡ sửa state trước khi ném lỗi**. *Ví dụ ở `parking_app.py` v1:* Khi xe đã ở trong bãi mà `check_in` lại, hàm vẫn ném `ALREADY_INSIDE` nhưng đã tăng `self.occupied += 1` trước đó — chỉ khi kiểm tra `assert self.lot.occupied == 1` sau ngoại lệ mới bắt được lỗi này.

16. **Line coverage và branch coverage khác nhau thế nào?**
    - **Line coverage** đo phần trăm số dòng lệnh đã được thực thi.
    - **Branch coverage** đo phần trăm số nhánh điều kiện (`True` và `False` của mọi câu lệnh `if/else`) đã được chạy qua. *Ví dụ:* Nếu chỉ test `check_out(..., lost_ticket=True)` thì dòng `if lost_ticket:` đã chạy (line coverage 100% cho hàm đó), nhưng nhánh `False` (`lost_ticket=False`) chưa được kiểm tra nên branch coverage chỉ đạt 50%.

17. **Coverage 100% có bảo đảm hết lỗi không? Dẫn chứng.**
    - **Không.** Coverage chỉ cho biết code *đã được chạy qua*, không bảo đảm bộ test có `assert` đúng hay đã thử đúng giá trị biên.
    - **Dẫn chứng:** Trong `demo_coverage.py`, hàm `test_runs_everything_but_checks_nothing()` gọi qua các nhánh của `parking_fee` nhưng không có bất kỳ lệnh `assert` nào → vẫn đạt coverage cao và `PASS` kể cả khi công thức tính tiền bị sai; hoặc nếu mọi test đều dưới mức trần (`≤ 16h` xe máy), `return min(fee, cap)` vẫn chạy qua 100% nhưng mutant bỏ mức trần vẫn sống sót.

18. **Mutant bị killed nghĩa là gì? Mutant tương đương là gì?**
    - **Mutant bị killed:** Sau khi cố tình sửa nhỏ code ứng dụng (tạo mutant), chạy lại bộ test có ít nhất `1` test chuyển từ `PASS` sang `FAIL` — chứng tỏ bộ test đủ nhạy để phát hiện lỗi đó.
    - **Mutant tương đương (Equivalent Mutant):** Bản sửa đổi cú pháp nhưng cho kết quả **giống hệt bản gốc với mọi đầu vào hợp lệ** (ví dụ đổi `hours < 1` trong `parking_fee` thành `hours <= 0` khi `hours` luôn là số nguyên), nên không thể bị bất kỳ test nào tiêu diệt.

19. **FAIL do ứng dụng và FAIL do test: phân biệt bằng cách nào?**
    - Đối chiếu lại `expected` độc lập với **tài liệu Requirement gốc**:
      - Nếu `expected` tính đúng theo Requirement mà ứng dụng trả về giá trị khác → **FAIL do ứng dụng** (như `parked_hours` v1 trả `2` cho `60` phút thay vì `1`).
      - Nếu `expected` hiểu sai Requirement, viết nhầm assertion, hoặc truyền sai định dạng/ngày giờ trong test (như quên `timedelta` gây `INVALID_TIME`) → **FAIL do test**.

20. **Nguyên tắc FIRST gồm gì? Bài của em đáp ứng ra sao?**
    - **F – Fast:** Toàn bộ `56` test EduParking chạy trên bộ nhớ trong chưa tới `0.3` giây.
    - **I – Independent / Isolated:** Mọi test trong `test_parking_lot.py` dùng `setup_method` tạo `ParkingLot` mới, không phụ thuộc thứ tự.
    - **R – Repeatable:** Không dùng dữ liệu ngẫu nhiên hay phụ thuộc mạng/DB; ngày giờ cố định (`self.t_in`) nên chạy lại ở bất kỳ máy nào đều cho cùng kết quả.
    - **S – Self-validating:** Mọi test đều dùng `assert` / `pytest.raises` để tự kết luận `PASS`/`FAIL`, không cần đọc `print()` bằng mắt.
    - **T – Timely:** Thiết kế test data và `expected` độc lập từ 12 REQ trước khi sửa code ứng dụng sang v2.

### 4.2. Phân tích & Sửa 4 đoạn Code Review (A, B, C, D)

#### A — Không bao giờ đỏ

- **Phân tích lỗi:** Nếu `parking_fee("TRUCK", 1)` **không** ném `ValueError`, code chạy hết khối `try`, bỏ qua `except ValueError:` và thoát khỏi hàm mà không gặp bất kỳ lệnh `assert` thất bại nào → `pytest` mặc định kết luận `PASS` (kể cả khi hàm tính sai và không báo lỗi). Ngoài ra, `except ValueError:` cũng không kiểm tra thông điệp lỗi `"INVALID_VEHICLE"`.
- **Viết lại:**
  ```python
  def test_negative_unknown_vehicle():
      with pytest.raises(ValueError, match="INVALID_VEHICLE"):
          parking_fee("TRUCK", 1)
  ```

---
#### B — Hai lệnh trong `pytest.raises`

- **Phân tích lỗi:** Test `PASS` vì 2 nguyên nhân kết hợp:
  1. **Sai định dạng biển số:** `"59A-1111"` chỉ có `4` chữ số cuối (sai mẫu `NNL-NNNNN` của REQ-01), nên ngay lệnh `check_in` **thứ nhất** đã bị `can_enter` từ chối và ném `ValueError("NOT_ALLOWED")`.
  2. **Đặt cả 2 lệnh trong `with pytest.raises(ValueError):` không có `match=`:** Ngay khi lệnh thứ nhất ném `ValueError("NOT_ALLOWED")`, Python thoát khỏi khối `with` và kết luận `PASS`; lệnh `check_in` thứ hai không bao giờ được chạy tới.
- **Viết lại:** 
  ```python
  def test_negative_same_plate():
      lot = ParkingLot(2)
      lot.check_in("59A-11111", "CAR", IN)  # Arrange: xe đã vào bãi trước
      with pytest.raises(ValueError, match="ALREADY_INSIDE"):
          lot.check_in("59A-11111", "CAR", IN)  # Act & Assert
      assert lot.occupied == 1
  ```

---
#### C — Expected chép lại code

- **Phân tích lỗi:** Gán `expected = 5_000 + max(0, hours - 4) * 2_000` là chép lại công thức cài đặt của ứng dụng (thậm chí còn thiếu `min(..., 30_000)`). Nếu công thức này hiểu sai requirement hoặc thiếu mức trần thì cả code lẫn test đều sai giống nhau và test không thể phát hiện lỗi (*self-fulfilling test*). Ngoài ra tên hàm `test_fee` quá chung chung.
- **Viết lại:** 
  ```python
  def test_positive_six_hours_motorbike_fee_9000():
      hours = 6
      expected = 9_000
      assert parking_fee("MOTORBIKE", hours) == expected
  ```

---

#### D — Dùng chung dữ liệu

- **Kết quả khi chạy:** `1 passed, 1 failed`.
  - `test_positive_check_in` chạy trước làm tăng thuộc tính lớp `TestLot.lot.occupied` từ `0` lên `1` → `PASS`.
  - `test_positive_lot_starts_empty` chạy sau vẫn dùng chung chính đối tượng `TestLot.lot` đó nên `self.lot.occupied` đang là `1` thay vì `0` → **`FAIL`** (`assert 1 == 0`). Đây là lỗi mất **test isolation**.
- **Viết lại bằng `setup_method`:**
  ```python
  class TestLot:
      def setup_method(self):
          self.lot = ParkingLot(1)

      def test_positive_check_in(self):
          self.lot.check_in("59A-11111", "CAR", IN)
          assert self.lot.occupied == 1

      def test_positive_lot_starts_empty(self):
          assert self.lot.occupied == 0
  ```
---



