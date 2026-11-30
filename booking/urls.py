from django.urls import path
from . import api, views

urlpatterns = [
    path("", views.index, name="index"),
    path("api/register/", api.register),
    path("api/login/", api.login_view),
    path("api/logout/", api.logout_view),
    path("api/trains/", api.trains),
    path("api/trains/<int:train_id>/", api.train_detail),
    path("api/trains/<int:train_id>/delete/", api.train_delete_link),
    path("api/bookings/", api.bookings),
    path("api/bookings/<int:booking_id>/", api.booking_detail),
    path("api/pnr/<str:pnr>/", api.pnr_status),
    path("api/admin-stats/", api.admin_stats),
]
