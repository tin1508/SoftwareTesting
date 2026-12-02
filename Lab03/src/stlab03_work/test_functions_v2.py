"""Unit test cho PHẦN A (REQ-01 đến REQ-05): các hàm thuần."""
from datetime import datetime

import pytest

from parking_app_v2 import is_valid_plate, occupancy_rate, parked_hours, parking_fee

#REQ-01
class TestReq01Plate:
  def test_positive_standard_plate_is_valid(self):

    plate = "60A-43615"

    result = is_valid_plate(plate)

    assert result

  @pytest.mark.parametrize(
      "plate",
      ["", "60a-43615", "60A43615", "6A-43615", "60A-4361"]
  )
  def test_negative_invalid_plate_formats(self, plate):
    assert not is_valid_plate(plate)

  @pytest.mark.parametrize("plate", ["00A-00000", "99Z-99999"])
  def test_edge_min_and_max_plate_bounds(self, plate):
    assert is_valid_plate(plate)

#REQ-02
class TestReq02ParkedHours:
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

  @pytest.mark.parametrize(
        "t_out, expected",
        [
            (datetime(2026, 5, 2, 8, 0, 0), 1),
            (datetime(2026, 5, 2, 9, 0, 0), 1),
            (datetime(2026, 5, 2, 9, 1, 0), 2),
            (datetime(2026, 5, 2, 9, 0, 1), 2),
        ],
    )
  def test_edge_rounding_and_minimum_hours(self, t_out, expected):
        t_in = datetime(2026, 5, 2, 8, 0, 0)
        assert parked_hours(t_in, t_out) == expected

  #REQ-03
  class TestReq03MotorbikeFee:
    def test_positive_five_hours_motorbike_fee(self):
        vehicle, hours = "MOTORBIKE", 5
        fee = parking_fee(vehicle, hours)
        assert fee == 7_000

    @pytest.mark.parametrize("hours", [0, -1])
    def test_negative_hours_less_than_one_raises(self, hours):
        with pytest.raises(ValueError, match="INVALID_HOURS"):
            parking_fee("MOTORBIKE", hours)

    @pytest.mark.parametrize(
        "hours, expected",
        [
            (1, 5_000),
            (4, 5_000),
            (5, 7_000),
            (16, 29_000),
            (17, 30_000),
        ],
    )
    def test_edge_motorbike_tier_and_cap_boundaries(self, hours, expected):
        assert parking_fee("MOTORBIKE", hours) == expected

#REQ-04
class TestReq04CarFeeAndVehicle:
    def test_positive_five_hours_car_fee(self):

        vehicle, hours = "CAR", 5

        fee = parking_fee(vehicle, hours)

        assert fee == 50_000

    def test_negative_unknown_vehicle_raises(self):
        with pytest.raises(ValueError, match="INVALID_VEHICLE"):
            parking_fee("TRUCK", 2)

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
#REQ-05
class TestReq05OccupancyRate:
    def test_positive_occupancy_rate_float(self):

        occupied, capacity = 1, 3

        rate = occupancy_rate(occupied, capacity)

        assert rate == pytest.approx(33.3333, abs=1e-4)

    @pytest.mark.parametrize("capacity", [0, -5])
    def test_negative_non_positive_capacity_raises(self, capacity):
        with pytest.raises(ValueError, match="INVALID_CAPACITY"):
            occupancy_rate(1, capacity)

    @pytest.mark.parametrize("occupied, expected", [(0, 0.0), (10, 100.0)])
    def test_edge_empty_and_full_occupancy_rate(self, occupied, expected):
        assert occupancy_rate(occupied, 10) == expected

