# DjangoStudyProject

A learning project in Django 6.0 that shows practical Django skills. The target is a small social network (accounts, profiles, posts, feed, comments, likes, friends). Currently there is one app, `main`, with user accounts: registration (`/accounts/register/`, can be closed), login (`/accounts/login/`) and logout, and user profiles: view (`/users/<username>/`, signed-in users only) and edit your own (`/profile/edit/`), and posts: write them on your own profile, open one (`/posts/<id>/`), and edit or delete your own, and friends: the People page (`/people/`) and profiles let you send, cancel, accept, decline and remove friend requests, and a feed (`/`, signed-in users only) of your own and your friends' posts, newest first, 20 per page, with a new-post form, and comments: any signed-in user can comment on a post from its page and delete their own comments; each post shows its comment count, and likes: any signed-in user can like a post once and unlike it; each post shows its like count. All data is synthetic.

Rules for contributors and AI agents are in `CLAUDE.md`; the task list is in `docs/TASKS.md`.

## Features

- Registration (can be closed), login and logout with `django.contrib.auth`.
- Profiles with a display name, bio, city and an initials avatar.
- Posts: write, edit and delete your own.
- Friend requests: send, cancel, accept, decline and remove.
- A feed of your own and your friends' posts, 20 per page.
- Comments and likes on posts.
- A command that fills the site with synthetic demo data.

## Screenshots

Taken from the demo data, signed in as `demo`.

![Feed: the new-post form above friends' posts with comment and like counts](docs/screenshots/feed.png)

![Profile of an invented friend: initials avatar, bio, city, friend status and posts](docs/screenshots/profile.png)

![People page: one incoming friend request above the list of users and their friend status](docs/screenshots/people.png)

## Environment variables

The project does not start without `DJANGO_SECRET_KEY`. Names only are listed in `.env.example`.

| Variable | Meaning |
| --- | --- |
| `DJANGO_SECRET_KEY` | Required. No default. Generate one: `python -c "import secrets; print(secrets.token_urlsafe(50))"` |
| `DJANGO_DEBUG` | Debug mode is on only when this is exactly `1`. Anything else, or unset, means off. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names. Required when debug is off; the project refuses to start with an empty list. |
| `DJANGO_DEMO_PASSWORD` | Used only by `seed_demo`: the password of the `demo` account. It must pass the password validators. |
| `DJANGO_REGISTRATION_OPEN` | With debug off, registration is closed (the page returns 404) unless this is exactly `1`. With debug on, it is always open. |

With debug off, the project redirects HTTP to HTTPS, sets secure cookies, HSTS (3600 seconds, with subdomains), `nosniff`, `Referrer-Policy: same-origin` and `X-Frame-Options: DENY`.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # then fill in the values; .env is git-ignored
set -a; source .env; set +a   # load the variables into the shell
python manage.py migrate
python manage.py runserver
```

For local development set `DJANGO_DEBUG=1` and `DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1` in `.env`. Open http://127.0.0.1:8000/

## Demo data

Set `DJANGO_DEMO_PASSWORD` in `.env`, load it as above, then:

```bash
python manage.py seed_demo
```

It creates the `demo` account and invented users with profiles, posts, comments, likes, friends of `demo` and one pending friend request. Only `demo` can log in, and no account is staff. It is safe to run again: nothing is duplicated, and the `demo` password is reset to the variable's value.

Run it only on a fresh or demo-only database. An existing non-staff `demo` account gets its password reset, and the command stops, changing nothing, if one of the invented usernames belongs to an account with a password. If a seeded post or comment has been edited, a rerun adds the original again.

## Checks

Load `.env` first (see above), then:

```bash
python manage.py makemigrations --check --dry-run
python manage.py test
ruff check .
DJANGO_DEBUG=0 DJANGO_ALLOWED_HOSTS=localhost python manage.py check --deploy
```

Development-only tools (`ruff`, `pip-audit`): `pip install -r requirements-dev.txt`.

`check --deploy` reports one warning, `security.W021` (`SECURE_HSTS_PRELOAD`). The preload list needs a long HSTS period that `CLAUDE.md` does not allow without the owner's agreement, so the warning is expected for now.
