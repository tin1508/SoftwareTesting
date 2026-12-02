"""Unit test cho PHẦN B (REQ-04 check-in và REQ-06 đến REQ-12): lớp ParkingLot có state."""
from datetime import datetime

import pytest

from parking_app_v2 import ParkingLot

class ParkingLotCase:
    """Setup/Teardown dùng chung: mỗi test nhận một ParkingLot mới để bảo đảm isolation."""
    def setup_method(self):
        self.lot = ParkingLot(capacity=2)
        self.t_in = datetime(2026, 5, 2, 8, 0)
    def teardown_method(self):
        self.lot.inside.clear()
class TestReq06CanEnter(ParkingLotCase):
    def test_positive_valid_clean_plate_can_enter(self):
        plate = "60A-43615"
        assert self.lot.can_enter(plate)

    def test_negative_blacklisted_plate_can_enter(self):
        self.lot.blacklist.add("60A-43615")

        assert self.lot.can_enter("60A-43615") is False

    def test_negative_invalid_plate_cannot_enter(self):
        assert self.lot.can_enter("60a-43615") is False

    @pytest.mark.parametrize(
        "debt, expected",
        [(99_999, True), (100_000, True), (100_001, False)],
    )
    def test_edge_debt_around_100000_limit(self, debt, expected):
        self.lot.debts["60A-43615"] = debt
        assert self.lot.can_enter("60A-43615") is expected

class TestReq07CheckIn(ParkingLotCase):
    def test_positive_check_in_motorbike_updates_state(self):
      plate = "60A-43615"
      vehicle = "MOTORBIKE"
      self.lot.check_in(plate, vehicle, self.t_in)
      assert self.lot.occupied == 1
      assert self.lot.inside[plate] == ("MOTORBIKE", self.t_in)

    def test_positive_check_in_car_updates_state(self):
        self.lot.check_in("60C-46641", "CAR", self.t_in)
        assert self.lot.occupied == 1
        assert self.lot.inside["60C-46641"] == ("CAR", self.t_in)

    def test_edge_check_in_fills_last_available_spot(self):
        self.lot.check_in("51A-11111", "MOTORBIKE", self.t_in)
        self.lot.check_in("51A-22222", "CAR", self.t_in)
        assert self.lot.occupied == 2
        assert len(self.lot.inside) == 2

class TestReq04CheckInVehicle(ParkingLotCase):
    def test_negative_check_in_invalid_vehicle_raises(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            self.lot.check_in("55A-52222", "TRUCK", self.t_in)

class TestReq08LotFull(ParkingLotCase):
    def test_negative_lot_full_raises(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        self.lot.check_in("60C-46641", "CAR", self.t_in)
        with pytest.raises(ValueError, match="LOT_FULL"):
            self.lot.check_in("59A-33333", "MOTORBIKE", self.t_in)

    def test_negative_lot_full_keeps_state_unchanged(self):
        self.lot.check_in("59A-11111", "MOTORBIKE", self.t_in)
        self.lot.check_in("59A-22222", "CAR", self.t_in)
        with pytest.raises(ValueError):
            self.lot.check_in("59A-33333", "MOTORBIKE", self.t_in)
        assert self.lot.occupied == 2
        assert "59A-33333" not in self.lot.inside

    def test_edge_single_capacity_lot_full_on_second_entry(self):
        small_lot = ParkingLot(capacity=1)
        small_lot.check_in("59A-11111", "MOTORBIKE", self.t_in)
        with pytest.raises(ValueError, match="LOT_FULL"):
            small_lot.check_in("59A-22222", "MOTORBIKE", self.t_in)
        assert small_lot.occupied == 1

class TestReq09AlreadyInside(ParkingLotCase):
    def test_negative_already_inside_raises(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        with pytest.raises(ValueError, match="ALREADY_INSIDE"):
            self.lot.check_in("60A-43615", "MOTORBIKE", datetime(2026, 5, 2, 9, 0))

    def test_negative_already_inside_keeps_occupied_and_time(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        with pytest.raises(ValueError):
            self.lot.check_in("60A-43615", "MOTORBIKE", datetime(2026, 5, 2, 9, 0))
        assert self.lot.occupied == 1
        assert self.lot.inside["60A-43615"] == ("MOTORBIKE", self.t_in)

    def test_edge_full_lot_checks_capacity_before_already_inside(self):
        small_lot = ParkingLot(capacity=1)
        small_lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        with pytest.raises(ValueError, match="LOT_FULL"):
            small_lot.check_in("60A-43615", "MOTORBIKE", datetime(2026, 5, 2, 9, 0))

class TestReq10CheckOut(ParkingLotCase):
    def test_positive_check_out_returns_fee_and_updates_state(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        t_out = datetime(2026, 5, 2, 10, 0)
        fee = self.lot.check_out("60A-43615", t_out)
        assert fee == 5_000
        assert self.lot.occupied == 0
        assert "60A-43615" not in self.lot.inside
        assert self.lot.revenue == 5_000

    def test_positive_check_out_accumulates_revenue(self):
        self.lot.revenue = 20_000
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        fee = self.lot.check_out("60A-43615", datetime(2026, 5, 2, 13, 0))
        assert fee == 7_000
        assert self.lot.revenue == 27_000

    def test_edge_check_out_car_rounds_up_partial_hour(self):
        self.lot.check_in("60C-46641", "CAR", self.t_in)
        fee = self.lot.check_out("60C-46641", datetime(2026, 5, 2, 10, 1))
        assert fee == 30_000
        assert self.lot.occupied == 0
        assert self.lot.revenue == 30_000


class TestReq11NotInside(ParkingLotCase):
    def test_negative_check_out_not_inside_raises(self):
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("59A-99999", datetime(2026, 5, 2, 10, 0))

    def test_negative_second_check_out_raises_and_keeps_state(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        self.lot.check_out("60A-43615", datetime(2026, 5, 2, 10, 0))
        with pytest.raises(ValueError, match="NOT_INSIDE"):
            self.lot.check_out("60A-43615", datetime(2026, 5, 2, 11, 0))
        assert self.lot.occupied == 0
        assert self.lot.revenue == 5_000


class TestReq12LostTicket(ParkingLotCase):
    def test_positive_lost_ticket_adds_surcharge_to_fee_and_revenue(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        fee = self.lot.check_out("60A-43615", datetime(2026, 5, 2, 10, 0), lost_ticket=True)
        assert fee == 55_000
        assert self.lot.revenue == 55_000
        assert self.lot.occupied == 0
        assert "60A-43615" not in self.lot.inside

    def test_edge_lost_ticket_added_above_fee_cap(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        fee = self.lot.check_out("60A-43615", datetime(2026, 5, 3, 4, 0), lost_ticket=True)
        assert fee == 80_000
        assert self.lot.revenue == 80_000

    def test_edge_lost_ticket_false_explicit_no_surcharge(self):
        self.lot.check_in("60A-43615", "MOTORBIKE", self.t_in)
        fee = self.lot.check_out("60A-43615", datetime(2026, 5, 2, 10, 0), lost_ticket=False)
        assert fee == 5_000
        assert self.lot.revenue == 5_000


