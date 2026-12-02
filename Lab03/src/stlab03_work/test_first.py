from parking_app import parking_fee

def test_five_hours_parking_fee_cost_7000():
    vehicle, hours = "MOTORBIKE", 5 #arrange
    fee = parking_fee(vehicle, hours) #act
    assert fee == 7_000 #assert
