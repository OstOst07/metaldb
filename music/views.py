from urllib import request

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Avg, Count
import json
from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator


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

def home(request):
    # show a short preview row on the homepage (top rated bands)
    preview_bands = Band.objects.filter(is_archived=False).annotate(
        average_rating=Avg('review__rating'),
        review_count=Count('review__id')
    ).order_by('-average_rating', '-review_count')[:12]

    featured_band = None
    for band in preview_bands:
        if band.audio_url or band.album_cover_url:
            featured_band = band
            break
    if not featured_band and preview_bands:
        featured_band = preview_bands[0]

    return render(request, "home.html", {
        "preview_bands": preview_bands,
        "featured_band": featured_band,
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
    return user.groups.filter(name="Admin").exists()


@login_required
@user_passes_test(is_admin)
def admin_only_view(request):
    return JsonResponse({
        "message": "Admin access granted"
    })

from .models import AuditLog, Band, Genre, Person, BandPerson, Review

@csrf_exempt
def create_band_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    if not request.user.groups.filter(name="Admin").exists():
        return JsonResponse({"error": "Admin role required"}, status=403)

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
        audio_url=data.get("audio_url", "")
    )

    return JsonResponse({
        "message": "Band created successfully",
        "band": {
            "id": band.id,
            "name": band.name,
            "genre": band.genre.name,
            "formed_year": band.formed_year,
            "country": band.country,
            "image_url": band.image_url,
            "album_cover_url": band.album_cover_url,
            "audio_url": band.audio_url
        }
    }, status=201)


def create_band_form_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    if not request.user.groups.filter(name="Admin").exists():
        return JsonResponse({"error": "Admin role required"}, status=403)

    genres = Genre.objects.order_by("name").all()
    error = None

    if request.method == "POST":
        selected_genre = request.POST.get("genre", "") or ""
        new_genre = request.POST.get("new_genre", "") or ""
        genre_name = new_genre.strip() if new_genre.strip() else selected_genre.strip()

        if not genre_name:
            error = "Please choose an existing genre or enter a new one."
        else:
            genre, created = Genre.objects.get_or_create(name=genre_name)
            Band.objects.create(
                name=request.POST.get("name"),
                genre=genre,
                formed_year=request.POST.get("formed_year") or None,
                country=request.POST.get("country", ""),
                image_url=request.POST.get("image_url", "").strip(),
                album_cover_url=request.POST.get("album_cover_url", "").strip(),
                audio_url=request.POST.get("audio_url", "").strip()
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

    band = Band.objects.get(id=band_id)
    band.is_archived = True
    band.save()

    return redirect("/api/bands/admin/")

@csrf_exempt
def delete_band_view(request, band_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    band = Band.objects.get(id=band_id)
    band.delete()

    return redirect("/api/bands/admin/")


def admin_bands_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Login required"}, status=401)

    if not request.user.groups.filter(name="Admin").exists():
        return JsonResponse({"error": "Admin role required"}, status=403)

    bands = Band.objects.filter(is_archived=False)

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

@csrf_exempt
def edit_genre_view(request, genre_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    genre = Genre.objects.get(id=genre_id)
    data = json.loads(request.body)

    genre.name = data.get("name", genre.name)
    genre.save()

    return JsonResponse({
        "message": "Genre updated",
        "id": genre.id
    })


@csrf_exempt
def delete_genre_view(request, genre_id):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

    genre = Genre.objects.get(id=genre_id)
    genre.delete()

    return JsonResponse({
        "message": "Genre deleted"
    })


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

def admin_people_view(request):
    people = Person.objects.all()

    return render(request, "admin_people.html", {
        "people": people
    })

@csrf_exempt
def add_band_person_view(request):
    if request.method != "POST":
        return JsonResponse({"error": "POST required"}, status=405)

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

    link = BandPerson.objects.get(id=link_id)
    link.delete()

    return JsonResponse({
        "message": "Person removed from band successfully"
    })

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
   from django.http import JsonResponse
from .models import Band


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

    return render(request, "band_detail.html", {
        "band": band,
        "people": people,
        "reviews": reviews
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


def person_detail_view(request, person_id):
    person = get_object_or_404(Person, id=person_id)

    return render(request, "person_detail.html", {
        "person": person
    })