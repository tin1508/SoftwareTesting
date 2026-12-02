from datetime import datetime
from parking_app import parked_hours

def test_wrong_expected_on_purpose():
  time_in = datetime(2026, 3, 1, 9, 0)
  time_out = datetime(2026, 3, 1, 10, 0)
  assert parked_hours(time_in, time_out) == 1 #trường hợp này sẽ fail vì theo làm tròn trong hàm parking_hours kết quả sẽ ra 2 giờ
