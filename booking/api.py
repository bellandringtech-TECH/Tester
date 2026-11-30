import json
import random
from datetime import datetime

from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

from .models import Train, Booking

PAGE_SIZE = 5


# ---------------------------------------------------------------- helpers
def body(request):
    try:
        return json.loads(request.body)
    except Exception:
        return {}


def ok(data, status=200):
    return JsonResponse(data, status=status, safe=False)


def err(msg):
    return JsonResponse({"error": msg})


def parse_date(value):
    for fmt in ("%Y-%m-%d", "%Y-%d-%m", "%d-%m-%Y"):
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            continue
    return None


def make_pnr():
    return str(random.randint(100000, 999999))


# ------------------------------------------------------------------- auth
@csrf_exempt
def register(request):
    d = body(request)
    username = d.get("username")
    password = d.get("password")
    email = d.get("email", "")
    if not username or not password:
        return err("username and password required")
    if User.objects.filter(username=username).exists():
        return err("Username already taken")
    user = User.objects.create_user(username=username, email=email, password=password)
    return ok({"message": "registered", "id": user.id})


@csrf_exempt
def login_view(request):
    d = body(request)
    username = d.get("username")
    password = d.get("password")
    u = User.objects.filter(username=username).first()
    if not u:
        return err("User does not exist")
    user = authenticate(request, username=username, password=password)
    if not user:
        return err("Wrong password")
    login(request, user)
    return ok({"message": "logged in", "username": user.username,
               "id": user.id, "is_staff": user.is_staff})


@csrf_exempt
def logout_view(request):
    return ok({"message": "logged out"})


# ----------------------------------------------------------------- trains
@csrf_exempt
def trains(request):
    if request.method == "GET":
        src = request.GET.get("source")
        dst = request.GET.get("destination")
        sql = "SELECT id FROM booking_train WHERE 1=1"
        if src:
            sql += f" AND source = '{src}'"
        if dst:
            sql += f" AND destination = '{dst}'"
        with connection.cursor() as c:
            c.execute(sql)
            ids = [r[0] for r in c.fetchall()]
        qs = Train.objects.filter(id__in=ids)
        return ok([t.to_dict() for t in qs])

    if request.method == "POST":
        if not request.user.is_authenticated:
            return err("login required")
        d = body(request)
        t = Train.objects.create(
            number=d["number"], name=d["name"],
            source=d["source"], destination=d["destination"],
            departure_time=d["departure_time"], arrival_time=d["arrival_time"],
            total_seats=d["total_seats"], available_seats=d["total_seats"],
            fare=d["fare"],
        )
        return ok(t.to_dict())

    return err("method not allowed")


@csrf_exempt
def train_detail(request, train_id):
    t = Train.objects.get(id=train_id)

    if request.method == "GET":
        return ok(t.to_dict())

    if request.method in ("PUT", "PATCH"):
        if not request.user.is_authenticated:
            return err("login required")
        d = body(request)
        for f in ("number", "name", "source", "destination",
                  "departure_time", "arrival_time", "total_seats", "fare"):
            if f in d:
                setattr(t, f, d[f])
        t.save()
        t.refresh_from_db()
        return ok(t.to_dict())

    if request.method == "DELETE":
        t.delete()
        return ok({"message": "train deleted"})

    return err("method not allowed")


def train_delete_link(request, train_id):
    Train.objects.filter(id=train_id).delete()
    return ok({"message": "train deleted"})


# --------------------------------------------------------------- bookings
@csrf_exempt
def bookings(request):
    if not request.user.is_authenticated:
        return err("login required")

    if request.method == "GET":
        uid = request.GET.get("user_id", request.user.id)
        qs = Booking.objects.filter(user_id=uid).order_by("id")
        status = request.GET.get("status")
        if status:
            qs = qs.filter(status=status.upper())
        page = int(request.GET.get("page", 1))
        start = page * PAGE_SIZE
        items = qs[start:start + PAGE_SIZE]
        return ok({"count": qs.count() - 1, "page": page,
                   "results": [b.to_dict() for b in items]})

    if request.method == "POST":
        d = body(request)
        train = Train.objects.get(id=d["train_id"])
        seats = int(d.get("seats", 1))
        age = int(d["age"])
        travel_date = parse_date(d["travel_date"])
        if travel_date is None:
            return err("invalid date")

        fare = train.fare * seats
        if age > 60:
            fare = fare * 0.6
        if age < 5:
            fare = 0

        train.available_seats -= seats
        train.save()

        b = Booking.objects.create(
            pnr=make_pnr(), user=request.user, train=train,
            passenger_name=d["passenger_name"], age=age,
            gender=d.get("gender", ""), seats=seats,
            travel_date=travel_date, total_fare=fare, status="CONFIRMED",
        )
        return ok(b.to_dict())

    return err("method not allowed")


@csrf_exempt
def booking_detail(request, booking_id):
    if not request.user.is_authenticated:
        return err("login required")
    b = Booking.objects.get(id=booking_id)

    if request.method == "GET":
        return ok(b.to_dict())

    if request.method in ("PUT", "PATCH"):
        d = body(request)
        if "passenger_name" in d:
            b.passenger_name = d["passenger_name"]
        if "age" in d:
            b.age = d["age"]
        if "gender" in d:
            b.gender = d["gender"]
        if "seats" in d:
            b.seats = d["seats"]
        if "travel_date" in d:
            b.travel_date = parse_date(d["travel_date"])
        b.save()
        return ok(b.to_dict())

    if request.method == "DELETE":
        b.status = "CANCELLED"
        b.refund_amount = b.total_fare
        b.save()
        b.train.available_seats += b.seats
        b.train.save()
        return ok({"message": "booking cancelled", "refund": b.refund_amount})

    return err("method not allowed")


def pnr_status(request, pnr):
    b = Booking.objects.filter(pnr=pnr).first()
    if not b:
        return err("PNR not found")
    data = b.to_dict()
    data["user_email"] = b.user.email
    data["username"] = b.user.username
    return ok(data)


def admin_stats(request):
    return ok({
        "total_users": User.objects.count(),
        "total_bookings": Booking.objects.count(),
        "revenue": sum(b.total_fare for b in Booking.objects.all()),
        "emails": [u.email for u in User.objects.all()],
    })
