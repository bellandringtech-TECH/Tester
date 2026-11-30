from django.db import models
from django.contrib.auth.models import User


class Train(models.Model):
    number = models.CharField(max_length=10)
    name = models.CharField(max_length=100)
    source = models.CharField(max_length=60)
    destination = models.CharField(max_length=60)
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    total_seats = models.IntegerField()
    available_seats = models.IntegerField()
    fare = models.FloatField()

    def to_dict(self):
        return {
            "id": self.id, "number": self.number, "name": self.name,
            "source": self.source, "destination": self.destination,
            "departure_time": self.departure_time.strftime("%H:%M"),
            "arrival_time": self.arrival_time.strftime("%H:%M"),
            "total_seats": self.total_seats, "available_seats": self.available_seats,
            "fare": self.fare,
        }

    def __str__(self):
        return f"{self.number} {self.name}"


class Booking(models.Model):
    pnr = models.CharField(max_length=6, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    train = models.ForeignKey(Train, on_delete=models.CASCADE)
    passenger_name = models.CharField(max_length=50)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)
    seats = models.IntegerField()
    travel_date = models.DateField()
    total_fare = models.FloatField()
    status = models.CharField(max_length=15, default="CONFIRMED")
    refund_amount = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def to_dict(self):
        return {
            "id": self.id, "pnr": self.pnr, "user_id": self.user_id,
            "train_id": self.train_id, "train": self.train.name,
            "passenger_name": self.passenger_name, "age": self.age,
            "gender": self.gender, "seats": self.seats,
            "travel_date": str(self.travel_date), "total_fare": self.total_fare,
            "status": self.status, "refund_amount": self.refund_amount,
        }
