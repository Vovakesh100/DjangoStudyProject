# DjangoStudyProject

A learning project in Django 6.0: a small social network with accounts, profiles, posts, a friends feed, comments and likes. All data is synthetic.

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
| `DJANGO_DEMO_PASSWORD` | The password of the `demo` account, set by `seed_demo`. It must pass the password validators. |
| `DJANGO_SHOW_DEMO_LOGIN` | When exactly `1`, the login page shows `demo` and the value of `DJANGO_DEMO_PASSWORD` to everyone. For a public demo only. |
| `DJANGO_REGISTRATION_OPEN` | With debug off, registration is closed (the page returns 404) unless this is exactly `1`. With debug on, it is always open. |

With debug off, the project redirects HTTP to HTTPS, sets secure cookies, HSTS (3600 seconds, with subdomains), `nosniff`, `Referrer-Policy: same-origin` and `X-Frame-Options: DENY`.

## Run locally

Needs Python 3.12 or newer.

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

It creates the `demo` account, whose password is the value of `DJANGO_DEMO_PASSWORD`, and invented users with profiles, posts, comments, likes, friends of `demo` and one pending friend request. Only `demo` can log in, and no account is staff. It is safe to run again: nothing is duplicated, and the `demo` password is reset to the variable's value.

Run it only on a fresh or demo-only database. An existing non-staff `demo` account gets its password reset, and the command stops, changing nothing, if one of the invented usernames belongs to an account with a password. If a seeded post or comment has been edited, a rerun adds the original again.

### Reset the demo

Running `seed_demo` again is not a reset: everything visitors wrote or changed stays. To start over, stop the site, then, with `.env` loaded:

```bash
rm db.sqlite3
python manage.py migrate
python manage.py seed_demo
```

Create no staff or superuser account on a public demo database.

## Live demo

https://vovakesh100.pythonanywhere.com/

The login page shows the `demo` sign-in. Registration is closed. How the demo is deployed, updated and reset is in `docs/DEPLOY.md`.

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
