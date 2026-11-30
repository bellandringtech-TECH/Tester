# RailBook – Intentionally Buggy Railway Ticket Booking (Django)

A training project for **backend / API testing practice**. It contains many
deliberate bugs (functional, validation, API-contract, security, data integrity).
**Never deploy this to production.**

## Setup
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed          # creates admin/admin123, tester/test123 + 5 trains
python manage.py runserver
```
- Web UI: http://127.0.0.1:8000/
- Django admin: http://127.0.0.1:8000/admin/

## API endpoints (JSON; test with Postman / curl / pytest)
| Method | URL | Purpose |
|---|---|---|
| POST | /api/register/ | Register `{username,password,email}` |
| POST | /api/login/ | Login (session cookie) |
| POST | /api/logout/ | Logout |
| GET | /api/trains/?source=&destination= | Search trains |
| POST | /api/trains/ | Create train |
| GET/PUT/DELETE | /api/trains/<id>/ | Read / update / delete train |
| GET/POST | /api/bookings/?page=&status=&user_id= | List / create booking |
| GET/PUT/DELETE | /api/bookings/<id>/ | Read / update / cancel booking |
| GET | /api/pnr/<pnr>/ | PNR status |
| GET | /api/admin-stats/ | Admin statistics |

Sample booking body:
```json
{"train_id":1,"passenger_name":"Ravi","age":30,"gender":"Male","seats":2,"travel_date":"2026-12-25"}
```

