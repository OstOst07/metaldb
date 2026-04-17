from django.contrib import admin
from .models import Band, Genre


@admin.register(Band)
class BandAdmin(admin.ModelAdmin):
    list_display = ("name", "genre", "formed_year", "country")
    search_fields = ("name",)
    list_filter = ("genre", "country")


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    search_fields = ("name",)