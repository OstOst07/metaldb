from django.urls import path
from .views import admin_bands_view, delete_band_view, login_view, logout_view, admin_only_view, create_band_view, create_band_form_view, edit_band_view, archive_band_view

urlpatterns = [
    path("login/", login_view),
    path("logout/", logout_view),
    path("admin-only/", admin_only_view),
    path("bands/create/", create_band_view),
    path("bands/create-form/", create_band_form_view),
    path("bands/edit/<int:band_id>/", edit_band_view),
    path("bands/archive/<int:band_id>/", archive_band_view),
    path("bands/delete/<int:band_id>/", delete_band_view),
    path("bands/admin/", admin_bands_view),
]