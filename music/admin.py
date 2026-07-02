from django.contrib import admin
from .models import Band, Genre, Review

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("band", "rating")
    search_fields = ("band__name",)

@admin.register(Band)
class BandAdmin(admin.ModelAdmin):
    list_display = ("name", "genre", "formed_year", "country")
    search_fields = ("name",)
    list_filter = ("genre", "country")


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    search_fields = ("name",)
