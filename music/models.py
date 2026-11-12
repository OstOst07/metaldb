import urllib.parse

from django.db import models  # pyright: ignore[reportMissingModuleSource]
from django.contrib.auth.models import User  # pyright: ignore[reportMissingModuleSource]



class Genre(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Band(models.Model):
    name = models.CharField(max_length=200)
    genre = models.ForeignKey(Genre, on_delete=models.CASCADE)
    formed_year = models.IntegerField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    image_url = models.URLField(max_length=500, blank=True, default="")
    album_cover_url = models.URLField(max_length=500, blank=True, default="")
    audio_url = models.URLField(max_length=500, blank=True, default="")
    is_archived = models.BooleanField(default=False)

    def __str__(self):
        return self.name

    def spotify_embed_url(self):
        if not self.audio_url:
            return ""

        parsed = urllib.parse.urlparse(self.audio_url)
        if "spotify.com" not in parsed.netloc:
            return ""

        if parsed.path.startswith("/track/") or parsed.path.startswith("/album/") or parsed.path.startswith("/playlist/") or parsed.path.startswith("/episode/"):
            path = parsed.path.lstrip("/")
            return f"https://open.spotify.com/embed/{path}"

        # support URLs with query strings like ?
        path = parsed.path.strip("/")
        if path.startswith("track/") or path.startswith("album/") or path.startswith("playlist/") or path.startswith("episode/"):
            return f"https://open.spotify.com/embed/{path}"

        return ""
    
class Album(models.Model):
    title = models.CharField(max_length=200)
    band = models.ForeignKey(
        Band,
        on_delete=models.CASCADE,
        related_name="albums"
    )
    release_year = models.IntegerField(null=True, blank=True)
    cover_url = models.URLField(max_length=500, blank=True, default="")

    def __str__(self):
        return f"{self.title} - {self.band.name}"

class Track(models.Model):
    album = models.ForeignKey(
        Album,
        on_delete=models.CASCADE,
        related_name="tracks"
    )
    title = models.CharField(max_length=200)
    track_number = models.PositiveIntegerField()
    duration_seconds = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    class Meta:
        ordering = ["track_number"]

    def __str__(self):
        return f"{self.track_number}. {self.title}"

class BandMember(models.Model):
    band = models.ForeignKey(Band, on_delete=models.CASCADE, related_name='members')
    name = models.CharField(max_length=200)
    instrument = models.CharField(max_length=100)
    joined_year = models.IntegerField(null=True, blank=True)
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"{self.name} - {self.instrument}"

class Person(models.Model):
    name = models.CharField(max_length=200)
    birth_year = models.IntegerField(null=True, blank=True)
    death_year = models.IntegerField(null=True, blank=True)
    country = models.CharField(max_length=100, blank=True)
    image_url = models.URLField(max_length=500, blank=True, default="")
    bio = models.TextField(blank=True)
    band = models.ForeignKey(
        Band,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    def __str__(self):
        return self.name


class BandPerson(models.Model):
    band = models.ForeignKey(Band, on_delete=models.CASCADE)
    person = models.ForeignKey(Person, on_delete=models.CASCADE)
    role = models.CharField(max_length=100)
    joined_year = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return f"{self.person.name} in {self.band.name} as {self.role}"


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    band = models.ForeignKey(Band, on_delete=models.CASCADE)
    rating = models.IntegerField()
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_approved = models.BooleanField(default=True)
    is_hidden = models.BooleanField(default=False)


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} - {self.created_at}"


class ArtistFollow(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="artist_follows"
    )
    artist = models.ForeignKey(
        Person,
        on_delete=models.CASCADE,
        related_name="followers"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "artist"],
                name="unique_user_artist_follow"
            )
        ]

    def __str__(self):
        return f"{self.user.username} follows {self.artist.name}"


class BandFollow(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="band_follows"
    )
    band = models.ForeignKey(
        Band,
        on_delete=models.CASCADE,
        related_name="followers"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "band"],
                name="unique_user_band_follow"
            )
        ]

    def __str__(self):
        return f"{self.user.username} follows {self.band.name}"


class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    image_url = models.URLField(
        max_length=500,
        blank=True,
        default=""
    )

    bio = models.TextField(blank=True)

    def __str__(self):
        return self.user.username


