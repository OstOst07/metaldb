from django.urls import path
from .views import login_view, logout_view

urlpatterns = [
    path("login/", login_view),
    path("logout/", logout_view),
]

from .views import login_view, logout_view, admin_only_view, create_band_view

urlpatterns = [
    path("login/", login_view),
    path("logout/", logout_view),
    path("admin-only/", admin_only_view),
    path("bands/create/", create_band_view),
]