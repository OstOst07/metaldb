# Database Schema – MetalDB


## Users
- id (PK)
- username
- email
- password_hash
- created_at

---

## Artists
- id (PK)
- name
- country
- created_at

---

## Albums
- id (PK)
- title
- release_year
- artist_id (FK -> artists.id)
- created_at

---

## Genres
- id (PK)
- name

---

## Album Genres
- album_id (FK -> albums.id)
- genre_id (FK -> genres.id)

---

## Reviews
- id (PK)
- user_id (FK -> users.id)
- album_id (FK -> albums.id)
- rating
- comment
- created_at