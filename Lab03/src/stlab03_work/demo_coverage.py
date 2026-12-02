from parking_app_v2 import parking_fee


def test_runs_everything_but_checks_nothing():
    parking_fee("MOTORBIKE", 3)
    parking_fee("CAR", 20)
    for bad in (("TRUCK", 2), ("MOTORBIKE", 0)):
        try:
            parking_fee(*bad)
        except ValueError:
            pass
