from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login as auth_login
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Avg, Count, Value, Q
from django.db.models.functions import Coalesce
from .models import Review, UserProfile
import json
import random
from django.core.paginator import Paginator
import logging
import time
logger = logging.getLogger(__name__)


@csrf_exempt
def login_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)
    user = authenticate(
        username=data.get("username"),
        password=data.get("password")
    )

    if user:
        return JsonResponse({"message": "Login successful"})
    return JsonResponse({"error": "Invalid credentials"}, status=401)


def login_form_view(request):
    """Render web login form and create a session on successful authentication."""
    error = None
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            auth_login(request, user)
            return redirect("/")
        error = "Ugyldig brukernavn eller passord"

    return render(request, "login.html", {"error": error})


def register_view(request):
    """Create a normal (non-admin) user via web form and log them in."""
    error = None
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        if not username or not password:
            error = "Vennligst oppgi brukernavn og passord"
        elif password != password2:
            error = "Passordene matcher ikke"
        else:
            from django.contrib.auth.models import User
            if User.objects.filter(username=username).exists():
                error = "Brukernavnet er tatt"
            else:
                user = User.objects.create_user(username=username, password=password)
                UserProfile.objects.create(user=user)
                user.is_staff = False
                user.is_superuser = False
                user.save()
                auth_login(request, user)
                return redirect("/")
        

    return render(request, "register.html", {"error": error})

def home(request):
    # Trending bands
    trending_bands = Band.objects.filter(
        is_archived=False
    ).annotate(
        average_rating=Avg("review__rating"),
        review_count=Count("review__id", distinct=True),
        follower_count=Count("followers", distinct=True),
    ).order_by(
        "-follower_count",
        "-review_count",
        "-average_rating"
    )[:6]

    # Trending people
    trending_people = Person.objects.annotate(
        follower_count=Count("followers", distinct=True)
    ).order_by(
        "-follower_count",
        "name"
    )[:6]

    # Bands already used by your carousel
    preview_bands = Band.objects.filter(
        is_archived=False
    ).annotate(
        average_rating=Avg("review__rating"),
        review_count=Count("review__id")
    ).order_by(
        "-average_rating",
        "-review_count"
    )[:12]

    featured_band = None

    for band in preview_bands:
        if band.audio_url or band.album_cover_url:
            featured_band = band
            break

    if not featured_band and preview_bands:
        featured_band = preview_bands[0]

    recent_bands = Band.objects.filter(
        is_archived=False
    ).order_by("-id")[:6]

    return render(request, "home.html", {
        "preview_bands": preview_bands,
        "featured_band": featured_band,
        "recent_bands": recent_bands,
        "trending_bands": trending_bands,
        "trending_people": trending_people,
        "is_admin": is_admin(request.user),
    })

from django.contrib.auth import logout
from django.shortcuts import redirect

def logout_view(request):
    """Log out the current user.

    - If called via POST and expecting JSON, return a JSON response.
    - Otherwise (e.g. clicking the header link / GET), perform logout and
      redirect back to the homepage.
    """
    if request.method == "POST":
        logout(request)
        return JsonResponse({"message": "Logout successful"})

    # allow GET for convenience when using a simple anchor link
    logout(request)
    return redirect("/")

from django.contrib.auth.decorators import login_required, user_passes_test


def is_admin(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.is_staff
            or user.groups.filter(name="Admin").exists()
        )
    )


@login_required
@user_passes_test(is_admin)
def admin_only_view(request):
    return JsonResponse({
        "message": "Admin access granted"
    })

from .models import Album, AuditLog, ArtistFollow, Band, BandFollow, Genre, Person, BandPerson, Review, Track

@csrf_exempt
@csrf_exempt
@csrf_exempt
def create_band_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    data = json.loads(request.body)

    genre, created = Genre.objects.get_or_create(
        name=data.get("genre")
    )

    band = Band.objects.create(
        name=data.get("name"),
        genre=genre,
        formed_year=data.get("formed_year"),
        country=data.get("country", ""),
        image_url=data.get("image_url", ""),
        album_cover_url=data.get("album_cover_url", ""),
        audio_url=data.get("audio_url", ""),
        is_archived=not is_admin(request.user)
    )

    return JsonResponse({
        "message": "Band created successfully",
        "band": {
            "id": band.id,
            "name": band.name
        }
    }, status=201)

@login_required
@user_passes_test(is_admin)
def genres_admin_view(request):
    genres = Genre.objects.all().order_by("name")

    if request.method == "POST":
        name = request.POST.get("name", "").strip()

        if name:
            Genre.objects.get_or_create(name=name)

        return redirect("genres_admin")

    return render(request, "genres_admin.html", {
        "genres": genres
    })

def create_band_form_view(request):
    if not request.user.is_authenticated:
        return redirect("/api/login-form/")

    if not is_admin(request.user):
        return render(request, "access_denied.html", {
            "message": "Du må være administrator for å legge til band."
        })

    genres = Genre.objects.order_by("name").all()
    error = None

    if request.method == "POST":
        selected_genre = request.POST.get("genre", "") or ""
        new_genre = request.POST.get("new_genre", "") or ""
        genre_name = new_genre.strip() if new_genre.strip() else selected_genre.strip()

        name = request.POST.get("name", "").strip()
        formed_year = request.POST.get("formed_year") or None
        country = request.POST.get("country", "").strip()
        image_url = request.POST.get("image_url", "").strip()
        album_cover_url = request.POST.get("album_cover_url", "").strip()
        audio_url = request.POST.get("audio_url", "").strip()

        if not genre_name:
            error = "Please choose an existing genre or enter a new one."
        elif not name:
            error = "Please enter a band name."
        elif len(name) > 200:
            error = "Band name is too long. Max 200 characters."
        elif len(country) > 100:
            error = "Country/location is too long. Max 100 characters."
        elif len(image_url) > 500 or len(album_cover_url) > 500 or len(audio_url) > 500:
            error = "One of the URLs is too long. Please use a shorter link."
        else:
            genre, created = Genre.objects.get_or_create(name=genre_name)
            Band.objects.create(
                name=name,
                genre=genre,
                formed_year=formed_year,
                country=country,
                image_url=image_url,
                album_cover_url=album_cover_url,
                audio_url=audio_url
            )
            return redirect("/api/bands/admin/")

    return render(request, "create_band.html", {
        "genres": genres,
        "error": error
    })

def edit_band_view(request, band_id):
    band = Band.objects.get(id=band_id)

    if request.method == "POST":
        band.name = request.POST.get("name", band.name)
        band.country = request.POST.get("country", band.country)
        band.genre = Genre.objects.get(id=request.POST.get("genre"))
        band.image_url = request.POST.get("image_url", band.image_url).strip()
        band.album_cover_url = request.POST.get("album_cover_url", band.album_cover_url).strip()
        band.audio_url = request.POST.get("audio_url", band.audio_url).strip()
        band.save()

        return redirect("/api/bands/admin/")

    return render(request, "edit_band.html", {
        "band": band,
        "genres": Genre.objects.all()
    })
@csrf_exempt
def archive_band_view(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated or not is_admin(request.user):
        return JsonResponse({"error": "Admin role required"}, status=403)

    band = Band.objects.get(id=band_id)
    band.is_archived = True
    band.save()

    return redirect("/api/bands/admin/")

@csrf_exempt
def approve_band_view(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated or not is_admin(request.user):
        return JsonResponse({"error": "Admin role required"}, status=403)

    band = Band.objects.get(id=band_id)
    band.is_archived = False
    band.save()

    return redirect("/api/bands/admin/")

@csrf_exempt
def delete_band_view(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated or not is_admin(request.user):
        return JsonResponse({"error": "Admin role required"}, status=403)

    band = Band.objects.get(id=band_id)
    band.delete()

    return redirect("/api/bands/admin/")


def admin_bands_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    if not is_admin(request.user):
        return JsonResponse({"error": "Admin role required"}, status=403)

    bands = Band.objects.all().order_by('-is_archived', '-id')

    return render(request, "admin_bands.html", {
        "bands": bands
    })

@csrf_exempt
def create_genre_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)

    genre = Genre.objects.create(
        name=data.get("name")
    )

    return JsonResponse({
        "message": "Genre created",
        "id": genre.id
    })

@login_required
@user_passes_test(is_admin)
def edit_genre_view(request, genre_id):
    genre = get_object_or_404(Genre, id=genre_id)

    if request.method == "POST":
        name = request.POST.get("name", "").strip()

        if name:
            genre.name = name
            genre.save()

        return redirect("genres_admin")

    return render(request, "edit_genre.html", {
        "genre": genre
    })


@login_required
@user_passes_test(is_admin)
def delete_genre_view(request, genre_id):
    genre = get_object_or_404(Genre, id=genre_id)

    if request.method == "POST":
        genre.delete()

    return redirect("genres_admin")


@csrf_exempt
def create_person_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    data = json.loads(request.body)

    person = Person.objects.create(
        name=data.get("name"),
        birth_year=data.get("birth_year"),
        country=data.get("country", ""),
        image_url=data.get("image_url", ""),
        bio=data.get("bio", "")
    )

    return JsonResponse({
        "message": "Person created successfully",
        "person": {
            "id": person.id,
            "name": person.name,
            "birth_year": person.birth_year,
            "country": person.country,
            "image_url": person.image_url,
            "bio": person.bio
        }
    }, status=201)

@csrf_exempt
def delete_person_view(request, person_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    person = Person.objects.get(id=person_id)
    person.delete()

    return JsonResponse({
        "message": "Person deleted successfully"
    })

@login_required
@user_passes_test(is_admin)
def admin_people_view(request):
    people = Person.objects.all()

    return render(request, "admin_people.html", {
        "people": people,
        "is_admin": is_admin(request.user),
    })
@csrf_exempt
def add_band_person_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated or not is_admin(request.user):
        return JsonResponse({"error": "Admin role required"}, status=403)

    data = json.loads(request.body)

    band = Band.objects.get(id=data.get("band_id"))
    person = Person.objects.get(id=data.get("person_id"))

    link = BandPerson.objects.create(
        band=band,
        person=person,
        role=data.get("role"),
        joined_year=data.get("joined_year")
    )

    return JsonResponse({
        "message": "Person added to band successfully",
        "id": link.id
    }, status=201)


@csrf_exempt
def remove_band_person_view(request, link_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated or not is_admin(request.user):
        return JsonResponse({"error": "Admin role required"}, status=403)

    link = BandPerson.objects.get(id=link_id)
    link.delete()

    return JsonResponse({
        "message": "Person removed from band successfully"
    })

@login_required
@user_passes_test(is_admin)
def admin_cast_crew_view(request):

    if request.method == "POST":
        BandPerson.objects.create(
            band=Band.objects.get(id=request.POST.get("band_id")),
            person=Person.objects.get(id=request.POST.get("person_id")),
            role=request.POST.get("role")
        )

        return redirect("/api/bands/cast-crew/admin/")

    return render(request, "admin_cast_crew.html", {
        "bands": Band.objects.filter(is_archived=False),
        "people": Person.objects.all(),
        "links": BandPerson.objects.filter(band__is_archived=False)
    })

@login_required 
@user_passes_test(lambda user: user.is_staff)
def create_person_form_view(request):

    if request.method == "POST":
        Person.objects.create(
            name=request.POST.get("name"),
            birth_year=request.POST.get("birth_year") or None,
            country=request.POST.get("country", ""),
            image_url=request.POST.get("image_url", "").strip(),
            bio=request.POST.get("bio", "")
        )

        return redirect("/api/persons/admin/")

    return render(request, "create_person.html")


def browse_bands_api_view(request):
    search = request.GET.get("search")
    genre = request.GET.get("genre")
    country = request.GET.get("country")
    sort = request.GET.get("sort")

    bands = Band.objects.filter(is_archived=False)

    if search:
        bands = bands.filter(name__icontains=search)

    if genre:
        bands = bands.filter(genre__name__icontains=genre)

    if country:
        bands = bands.filter(country__icontains=country)

    if sort == "name":
        bands = bands.order_by("name")

    elif sort == "year":
        bands = bands.order_by("formed_year")

    data = []

    for band in bands:
        data.append({
            "id": band.id,
            "name": band.name,
            "genre": band.genre.name,
            "country": band.country,
            "formed_year": band.formed_year
        })

    return JsonResponse({"bands": data})

def public_bands_view(request):
    search = request.GET.get("search")
    genre = request.GET.get("genre")
    country = request.GET.get("country")
    sort = request.GET.get("sort")

    bands = Band.objects.filter(is_archived=False)

    if search:
        bands = bands.filter(name__icontains=search)

    if genre:
        bands = bands.filter(genre__name__icontains=genre)

    if country:
        bands = bands.filter(country__icontains=country)

    if sort == "name":
        bands = bands.order_by("name")
    elif sort == "year":
        bands = bands.order_by("formed_year")

    paginator = Paginator(bands, 10)
    page = request.GET.get("page")
    bands = paginator.get_page(page)

    return render(request, "bands.html", {
        "bands": bands
    })

def band_detail_api(request, band_id):
    band = get_object_or_404(Band, id=band_id)

    people = []

    for link in BandPerson.objects.filter(band=band):
        people.append({
            "id": link.person.id,
            "name": link.person.name,
            "role": link.role,
            "joined_year": link.joined_year,
        })

    rating = Review.objects.filter(band=band).aggregate(
        average_rating=Avg("rating"),
        review_count=Count("id")
    )

    data = {
        "id": band.id,
        "name": band.name,
        "genre": band.genre.name if band.genre else None,
        "country": band.country,
        "formed_year": band.formed_year,
        "people": people,
        "rating_summary": {
            "average_rating": rating["average_rating"],
            "review_count": rating["review_count"],
        }
    }

    return JsonResponse(data)

@csrf_exempt
def submit_review_api(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    band = get_object_or_404(Band, id=band_id)
    data = json.loads(request.body)

    review = Review.objects.create(
        band=band,
        rating=data.get("rating"),
        comment=data.get("comment", "")
    )

    AuditLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        action="SUBMIT_REVIEW",
        description=f"Review submitted for band {band.name}"
    )

    return JsonResponse({
        "message": "Review submitted",
        "review": {
            "id": review.id,
            "band": band.name,
            "rating": review.rating,
            "comment": review.comment
        }
    }, status=201)

def submit_review_form_view(request, band_id):
    if request.method == "POST":
        band = get_object_or_404(Band, id=band_id)

        try:
            rating = int(request.POST.get("rating") or 0)
        except (TypeError, ValueError):
            rating = 0

        comment = request.POST.get("comment", "")

        Review.objects.create(
            band=band,
            rating=rating,
            comment=comment,
            user=(request.user if request.user.is_authenticated else None)
        )

        return redirect(f"/api/bands/{band.id}/detail/")


def band_detail_view(request, band_id):
    band = get_object_or_404(Band, id=band_id)
    people = BandPerson.objects.filter(band=band)
    reviews = Review.objects.filter(band=band, is_approved=True, is_hidden=False).order_by('-created_at')
    user_is_admin = is_admin(request.user)

    is_following = False
    followers_count = band.followers.count() if hasattr(band, "followers") else 0
    if request.user.is_authenticated:
        is_following = BandFollow.objects.filter(user=request.user, band=band).exists()

    return render(request, "band_detail.html", {
        "band": band,
        "people": people,
        "reviews": reviews,
        "is_admin": user_is_admin,
        "is_following": is_following,
        "followers_count": followers_count
    })


@csrf_exempt
def edit_review_view(request, review_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    review = get_object_or_404(Review, id=review_id)

    # only the review owner may edit
    if not request.user.is_authenticated or review.user_id != request.user.id:
        return JsonResponse({"error": "Forbidden"}, status=403)

    try:
        rating = int(request.POST.get("rating") or 0)
    except (TypeError, ValueError):
        rating = review.rating

    comment = request.POST.get("comment", review.comment)

    review.rating = rating
    review.comment = comment
    review.save()

    return redirect(f"/api/bands/{review.band.id}/detail/")


@csrf_exempt
def delete_review_view(request, review_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    review = get_object_or_404(Review, id=review_id)

    # only the review owner may delete
    if not request.user.is_authenticated or review.user_id != request.user.id:
        return JsonResponse({"error": "Forbidden"}, status=403)

    band_id = review.band.id
    review.delete()

    return redirect(f"/api/bands/{band_id}/detail/")

@login_required
def delete_review_admin_view(request, review_id):
    # Kun admin
    if not request.user.is_staff:
        return redirect("bands")

    review = get_object_or_404(Review, id=review_id)
    band_id = review.band.id

    if request.method == "POST":
        review.delete()

    return redirect("band_detail", band_id=band_id)



def person_detail_view(request, person_id):
    person = get_object_or_404(Person, id=person_id)

    band_links = BandPerson.objects.filter(
        person=person,
        band__is_archived=False
    ).select_related("band")

    albums = []

    for link in band_links:
        albums.extend(
            link.band.albums.prefetch_related("tracks").all()
        )

    is_following = False
    followers_count = person.followers.count() if hasattr(person, "followers") else 0

    if request.user.is_authenticated:
        is_following = ArtistFollow.objects.filter(
            user=request.user,
            artist=person
        ).exists()

    return render(request, "person_detail.html", {
        "person": person,
        "band_links": band_links,
        "albums": albums,
        "is_following": is_following,
        "followers_count": followers_count,
    })


@csrf_exempt
def follow_band_view(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    band = get_object_or_404(Band, id=band_id)
    BandFollow.objects.get_or_create(user=request.user, band=band)
    return redirect("band_detail", band_id=band_id)


@csrf_exempt
def unfollow_band_view(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    band = get_object_or_404(Band, id=band_id)
    BandFollow.objects.filter(user=request.user, band=band).delete()
    return redirect("band_detail", band_id=band_id)


@csrf_exempt
def follow_artist_view(request, person_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    artist = get_object_or_404(Person, id=person_id)
    ArtistFollow.objects.get_or_create(user=request.user, artist=artist)
    return redirect("person_detail", person_id=person_id)


@csrf_exempt
def unfollow_artist_view(request, person_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    artist = get_object_or_404(Person, id=person_id)
    ArtistFollow.objects.filter(user=request.user, artist=artist).delete()
    return redirect("person_detail", person_id=person_id)


def album_detail_view(request, album_id):
    album = get_object_or_404(
        Album.objects.select_related("band").prefetch_related("tracks"),
        id=album_id
    )

    return render(request, "album_detail.html", {
        "album": album
    })


def track_detail_view(request, track_id):
    track = get_object_or_404(
        Track.objects.select_related("album__band"),
        id=track_id
    )

    duration = None
    if track.duration_seconds is not None:
        minutes = track.duration_seconds // 60
        seconds = track.duration_seconds % 60
        duration = f"{minutes}:{seconds:02d}"

    return render(request, "track_detail.html", {
        "track": track,
        "duration": duration
    })

def people_view(request):
    people = Person.objects.all()
    user_is_admin = is_admin(request.user)

    return render(request, "people.html", {
        "people": people,
        "is_admin": user_is_admin
    })


def health_check(request):
    return JsonResponse({
        "status": "healthy"
    })

from django.contrib.auth.models import User


@login_required
@user_passes_test(is_admin)
def monitoring_dashboard_view(request):
    context = {
        "status": "Healthy",
        "band_count": Band.objects.count(),
        "person_count": Person.objects.count(),
        "review_count": Review.objects.count(),
        "user_count": User.objects.count(),
    }

    return render(request, "monitoring_dashboard.html", context)



@login_required
def my_profile_view(request):
    profile, created = UserProfile.objects.get_or_create(
        user=request.user
    )

    if request.method == "POST":
        profile.image_url = request.POST.get("image_url", "").strip()
        profile.bio = request.POST.get("bio", "").strip()
        profile.save()

        return redirect("my_profile")

    followed_bands = BandFollow.objects.filter(
        user=request.user
    ).select_related("band")

    reviews = Review.objects.filter(
        user=request.user
    ).select_related("band").order_by("-created_at")

    return render(request, "my_profile.html", {
        "profile": profile,
        "followed_bands": followed_bands,
        "reviews": reviews,
    })

@login_required
def account_settings_view(request):
    error = None
    success = None

    if request.method == "POST":
        new_username = request.POST.get("username", "").strip()

        if not new_username:
            error = "Username cannot be empty."

        elif User.objects.filter(
            username=new_username
        ).exclude(id=request.user.id).exists():
            error = "That username is already taken."

        else:
            request.user.username = new_username
            request.user.save()
            success = "Username updated."

    return render(request, "account_settings.html", {
        "error": error,
        "success": success,
    })