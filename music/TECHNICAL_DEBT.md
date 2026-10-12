# Technical Debt Register

## Authentication

* Login API does not create a persistent session.
* Several admin endpoints are missing proper authorization checks.

## Band Management

* Edit band only updates name and country.
* Archive and delete logic should be separated more clearly.

## Person Management

* No edit person API.
* No UI for creating/editing people.

## Genre Management

* Genre APIs return JSON only.
* No admin UI for managing genres.

## Band-Person Links

* No UI for adding/removing people from bands.
* No validation against duplicate links.

## Frontend

* Minimal styling.
* Navigation is basic and should be improved.
* Success/error messages should be displayed in the UI.

## Code Quality

* Large views.py file should be split into smaller modules.
* Repeated admin permission checks should be refactored.
* Better error handling needed for missing database objects.
