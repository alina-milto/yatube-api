# Yatube API

[![CI](https://github.com/alina-milto/yatube-api/actions/workflows/main.yml/badge.svg)](https://github.com/alina-milto/yatube-api/actions/workflows/main.yml)
![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.2-092E20?logo=django&logoColor=white)

REST API for a small blogging platform: users publish posts with images,
comment on them, post to topic groups and follow other authors.
Authentication with JWT, interactive documentation with ReDoc.

> The starter project (post and comment models) and the API specification
> were provided by Yandex Practicum. My part is the REST API: serializers,
> viewsets, permissions, routes and JWT setup, the Group and Follow models,
> plus the later fixes, tests and CI.

## Highlights

- **JWT authentication** — get, refresh and verify tokens with SimpleJWT.
- **Ownership rules** — anyone can read; only the author can change or
  delete a post or a comment.
- **Nested routes** — comments live under their post:
  `/api/v1/posts/{post_id}/comments/`.
- **Follows with search** — follow other users, search your follows by
  username; following yourself or the same user twice is blocked both in
  the API and by database constraints.
- **No N+1 queries** — authors are loaded together with posts, checked by
  a test.
- **Limit/offset pagination** for the post list.
- **CI** — flake8, a missing-migrations check and pytest on every pull
  request.

## Tech stack

Python 3.13 · Django 5.2 · Django REST Framework · SimpleJWT ·
drf-nested-routers · SQLite · pytest · GitHub Actions

## Run locally

```bash
git clone https://github.com/alina-milto/yatube-api.git
cd yatube-api
python -m venv venv
source venv/bin/activate        # Windows: source venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env
cd yatube_api
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- API documentation: http://127.0.0.1:8000/redoc/
- Admin site (groups are created here): http://127.0.0.1:8000/admin/

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## API

Read requests are open to everyone; all other requests need the header
`Authorization: Bearer <access_token>`.

| Method | Endpoint | Description |
| --- | --- | --- |
| POST | `/api/v1/jwt/create/` | Get access and refresh tokens |
| POST | `/api/v1/jwt/refresh/` | Refresh the access token |
| POST | `/api/v1/jwt/verify/` | Verify a token |
| GET, POST | `/api/v1/posts/` | List posts (`?limit=&offset=`), create a post |
| GET, PUT, PATCH, DELETE | `/api/v1/posts/{id}/` | View a post; change or delete your own |
| GET, POST | `/api/v1/posts/{post_id}/comments/` | List and add comments |
| GET, PUT, PATCH, DELETE | `/api/v1/posts/{post_id}/comments/{id}/` | View a comment; change or delete your own |
| GET | `/api/v1/groups/`, `/api/v1/groups/{id}/` | List groups, view a group |
| GET, POST | `/api/v1/follow/` | Your follows (`?search=`), follow a user |

Example:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/follow/ \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"following": "leo"}'
```

```json
{"user": "alina", "following": "leo"}
```

## Author

Alina Milto — [GitHub](https://github.com/alina-milto)
