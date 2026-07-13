from django.urls import path
from .views import add_band_person_view, admin_bands_view, admin_cast_crew_view, admin_people_view, band_detail_api, browse_bands_api_view, create_genre_view, create_person_form_view, create_person_view, delete_band_view, delete_genre_view, delete_person_view, edit_genre_view, login_view, logout_view, admin_only_view, create_band_view, create_band_form_view, edit_band_view, archive_band_view, public_bands_view, remove_band_person_view, band_detail_view, submit_review_api, submit_review_form_view, edit_review_view, delete_review_view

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
    path("genres/create/", create_genre_view),
    path("genres/edit/<int:genre_id>/", edit_genre_view),
    path("genres/delete/<int:genre_id>/", delete_genre_view),
    path("persons/create/", create_person_view),
    path("persons/delete/<int:person_id>/", delete_person_view),
    path("persons/admin/", admin_people_view),
    path("bands/add-person/", add_band_person_view),
    path("bands/remove-person/<int:link_id>/", remove_band_person_view),
    path("bands/cast-crew/admin/", admin_cast_crew_view),
    path("persons/create-form/", create_person_form_view),
    path("bands/browse/", browse_bands_api_view),
    path("bands/", public_bands_view, name="bands"), 
    path("bands/<int:band_id>/", band_detail_api, name="band_detail_api"),
    path("bands/<int:band_id>/detail/", band_detail_view, name="band_detail"),
    path("bands/<int:band_id>/reviews/submit/", submit_review_api, name="submit_review_api"),
    path("bands/<int:band_id>/reviews/submit-form/", submit_review_form_view, name="submit_review_form"),
    path("bands/<int:band_id>/detail/", band_detail_view, name="band_detail"),  
    path("reviews/<int:review_id>/edit/", edit_review_view, name="edit_review"),
    path("reviews/<int:review_id>/delete/", delete_review_view, name="delete_review"),
]

