from django.contrib import admin
from .models import Band, Genre, Review, AuditLog

@admin.register(Band)
class BandAdmin(admin.ModelAdmin):
    list_display = ("name", "genre", "formed_year", "country")
    search_fields = ("name",)
    list_filter = ("genre", "country")


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    search_fields = ("name",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = (
        "band",
        "rating",
        "is_approved",
        "is_hidden",
        "created_at",
    )

    list_filter = (
        "is_approved",
        "is_hidden",
    )

    search_fields = (
        "band__name",
        "comment",
    )

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ("user", "action", "created_at")
    search_fields = ("action", "description", "user__username")