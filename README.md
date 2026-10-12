# MetalDB 🤘

## Overview

MetalDB is a full-stack web application for metal music enthusiasts. It brings together information about bands, artists, albums, tracks, and music genres in one place.

Users can browse music information, write reviews, follow bands and artists, and manage their profiles. Administrators have access to additional tools for managing the application's content.

The project is built with Django and PostgreSQL, with Docker used to run the application and database in containers.

## Features

### User Features

* Browse bands and people.
* View detailed information about bands and artists.
* Explore albums and tracks.
* Submit reviews and ratings for bands.
* Follow bands and artists.
* Manage a profile, including a profile picture URL and biography.
* Register, log in, and log out.

### Administration

* Create and manage bands.
* Manage people and music genres.
* Associate people with bands and their roles.
* Manage reviews.
* Archive or approve bands where supported.
* Access application monitoring information.

## Technology Stack

| Technology       | Purpose                                        |
| ---------------- | ---------------------------------------------- |
| Python           | Backend programming language                   |
| Django           | Web framework and application logic            |
| PostgreSQL       | Relational database                            |
| HTML and CSS     | Page structure and styling                     |
| Django Templates | Rendering dynamic pages                        |
| Docker           | Running the application in containers          |
| Docker Compose   | Managing the application and database services |
| Pytest           | Automated testing                              |
| Git              | Version control                                |

## Application Architecture

MetalDB is organised into several components that work together.

### Frontend

The frontend is the part of the application users interact with. It uses HTML, CSS, and Django templates to display pages, forms, buttons, and information retrieved from the backend.

### Backend

The backend is built with Django and handles application logic, incoming requests, user authentication, permissions, and interactions with the database.

The main components include:

* `music/urls.py` — maps URL patterns to view functions.
* `music/views.py` — contains the logic for handling requests and returning responses.
* `music/models.py` — defines the data models used by the application.
* `music/templates/` — contains the HTML templates used to render pages.

### Database

PostgreSQL stores the application's data. Django models define the structure of the data and its relationships.

The main models include bands, genres, albums, tracks, people, band members, reviews, user profiles, and follows.

For example, a band is associated with a genre, an album belongs to a band, and a track belongs to an album.

### Request Flow

A typical request follows this flow:

1. A user opens a page or submits a form.
2. Django matches the requested URL to a view.
3. The view processes the request and interacts with the database when necessary.
4. Django returns a response, often by rendering a template.
5. The browser displays the result to the user.

## Running the Project Locally

### Prerequisites

Make sure you have the following installed:

* Git
* Docker Desktop with Docker Compose
* A code editor, such as Visual Studio Code

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <project-directory>
```

Replace the placeholders with the actual repository URL and directory name.

### 2. Configure Environment Variables

Check the project's configuration and environment files before starting the application. Set the required database credentials and Django settings.

Do not commit real passwords, secret keys, or other sensitive configuration values to Git.

### 3. Start the Application

From the directory containing `docker-compose.yml` or `compose.yaml`, run:

```bash
docker compose up --build -d
```

This builds the necessary images if needed and starts the services in the background.

### 4. Open the Application

Open the application in your browser:

```text
http://localhost:8000/
```

The application and database must be running for the site to be available.

### 5. Check the Containers

To check which services are running:

```bash
docker compose ps
```

To view application logs:

```bash
docker compose logs web
```

To stop the services:

```bash
docker compose down
```

## Accessing the Development Server from Other Devices

To access a locally running development server from another device on the same network:

1. Find the computer's local IPv4 address using `ipconfig` in Windows PowerShell.

2. Make sure the Django server listens on the appropriate network interface. For a directly run Django development server, use:

   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

3. Make sure Django's `ALLOWED_HOSTS` and the computer's firewall allow the connection.

4. Open `http://<your-local-ip>:8000/` on the other device.

If you are running the project through Docker, also check the port mapping and server command in the Docker configuration.

**Security note:** The Django development server is intended for development, not production. Do not expose a debug-enabled development environment to the public internet. Production deployments require appropriate settings, secure secrets, and a properly configured web server.

## Testing

The project uses Pytest for testing.

Run the tests using the project's configured test command and environment. When running the application through Docker, the test command may need to be executed inside the web container.

## Version Control

Git is used to track changes to the source code and support collaboration. Commit messages should describe the changes made, and shared branches should be kept up to date.

## Project Status

MetalDB is an ongoing development project. Its features and configuration may change as the application is improved.
