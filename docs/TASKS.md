# Tasks

Owner: Tech Lead. Rules are in `CLAUDE.md` (Roles, Workflow, Security).

One task per branch `task/<id>-<slug>`, one PR per task. A task is marked `done` in the same PR that completes it. Status values: `todo`, `in progress`, `done`.

Entry format:

```
## TASK-NN: <title>
- Status: todo
- Role: Developer | Designer | Tester
- Branch: task/<id>-<slug>
- Goal: <one or two sentences>
- Acceptance criteria:
  - [ ] <checkable statement>
```

Checks required for every PR (from `CLAUDE.md`): `python manage.py check --deploy` with production variables set, `python manage.py makemigrations --check --dry-run`, `python manage.py test`, `ruff check .`.

---

## TASK-01: Security settings
- Status: done
- Role: Developer
- Branch: task/01-security-settings
- Goal: Bring `ZeroCoder/settings.py` in line with the Security > Settings section of `CLAUDE.md`.
- Acceptance criteria:
  - [x] `SECRET_KEY` is read from the environment with no default; the `django-insecure-...` value is removed; a missing key stops startup with a clear error.
  - [x] `DEBUG` is `False` unless `DJANGO_DEBUG` is exactly `1`.
  - [x] `ALLOWED_HOSTS` comes from `DJANGO_ALLOWED_HOSTS`; with `DEBUG=False` and an empty list, startup fails with a clear error.
  - [x] With `DEBUG=False`: `SECURE_SSL_REDIRECT=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `SECURE_HSTS_SECONDS=3600`, `SECURE_HSTS_INCLUDE_SUBDOMAINS=True`, `SECURE_CONTENT_TYPE_NOSNIFF=True`, `SECURE_REFERRER_POLICY="same-origin"`, `X_FRAME_OPTIONS="DENY"`.
  - [x] The four password validators are unchanged.
  - [x] `python manage.py check --deploy` passes with production variables set.
  - [x] `README.md` lists the environment variables and how to run locally.

## TASK-02: Template title and unused import
- Status: done
- Role: Developer
- Branch: task/task-02-title-and-import
- Goal: Remove the duplicate `<title>` from the layout and the unused import from `main/views.py`.
- Acceptance criteria:
  - [x] Each rendered page has exactly one `<title>` element.
  - [x] `main/views.py` has no unused import.
  - [x] `ruff check .` passes.

## TASK-03: Tests for `/` and `/new`
- Status: done
- Role: Developer (Tester verifies)
- Branch: task/task-03-page-tests
- Goal: Cover the two existing pages with tests in `main/tests.py`.
- Acceptance criteria:
  - [x] `/` returns 200 and contains its heading text.
  - [x] `/new` returns 200 and contains its heading text.
  - [x] Both pages are reachable without logging in.
  - [x] Tests run with `DEBUG=False` defaults and use `secure=True` where `SECURE_SSL_REDIRECT` applies; no security setting is disabled to pass.
  - [x] `python manage.py test` passes.

## TASK-04: Visual design
- Status: done
- Role: Designer
- Branch: task/task-04-design
- Goal: Replace the current pink background with the design recorded in `docs/DESIGN.md`, in one PR.
- Acceptance criteria:
  - [x] `docs/DESIGN.md` records colours, type scale, spacing, components and breakpoints (from Figma if the connector is available, otherwise decided by the Designer).
  - [x] Only `main/static/main/css/main.css`, static images and template class names change; no Python code, models, views or URLs.
  - [x] Text contrast is at least 4.5:1, focus states are visible, meaningful images have `alt` text, no information is carried by colour alone.
  - [x] Any non-code asset is recorded in `docs/ASSETS.md`.

## TASK-05: User accounts
- Status: done
- Role: Developer
- Branch: task/task-05-accounts
- Goal: Registration, login and logout using `django.contrib.auth` only.
- Acceptance criteria:
  - [x] Registration uses a Django form with server-side validation and the existing password validators.
  - [x] Login and logout use `django.contrib.auth`; logout is a `POST`.
  - [x] Navigation shows login/registration for anonymous users and logout for signed-in users.
  - [x] No custom password handling and no default superuser.
  - [x] Tests cover registration, login, logout and invalid input.

## TASK-06: Profile
- Status: done
- Role: Developer
- Branch: task/task-06-profile
- Goal: A profile model linked to the user, a profile page and an edit form.
- Acceptance criteria:
  - [x] Profile model is linked to the user and created for each new user; fields are defined by the Tech Lead in the PR description before coding (no image field, see OQ-01).
  - [x] Profile page is visible to signed-in users.
  - [x] A user can edit only their own profile; editing another profile is rejected on the server.
  - [x] Migration included; `makemigrations --check` is clean.
  - [x] Tests cover view, edit own, and edit someone else's (rejected).

## TASK-07: Posts
- Status: done
- Role: Developer
- Branch: task/task-07-posts
- Goal: Post model with create, view, edit and delete.
- Acceptance criteria:
  - [x] Post has an author, text and creation time.
  - [x] Create, edit and delete are `POST` requests with CSRF protection.
  - [x] Only the author can edit or delete a post; other users are rejected on the server.
  - [x] User text is escaped in templates (no `|safe`, no `mark_safe`).
  - [x] Migration included; tests cover create, edit/delete by author, and rejection for others.

## TASK-08: Friends
- Status: done
- Role: Developer
- Branch: task/task-08-friends
- Goal: Friend requests between users.
- Acceptance criteria:
  - [x] A user can send, accept, decline and remove a friend relation; each action is a `POST`.
  - [x] A People page lists users with the friend action for each.
  - [x] A user cannot send a request to themselves or create a duplicate.
  - [x] Only the recipient can accept or decline a request.
  - [x] Migration included; tests cover each action and the rejection cases.

## TASK-09: Feed
- Status: done
- Role: Developer
- Branch: task/task-09-feed
- Goal: A feed page of posts for the signed-in user.
- Acceptance criteria:
  - [x] `/` is the feed; the placeholder page `/new` is removed.
  - [x] Feed requires login.
  - [x] Posts are ordered newest first; scope (own plus friends' or all) follows the answer to OQ-02.
  - [x] Tests cover ordering, scope, and redirect for anonymous users.

## TASK-10: Comments
- Status: done
- Role: Developer
- Branch: task/task-10-comments
- Goal: Comments on posts.
- Acceptance criteria:
  - [x] A signed-in user can add a comment to a post via a form (`POST`, CSRF).
  - [x] Only the comment author can delete their comment.
  - [x] User text is escaped in templates.
  - [x] Migration included; tests cover add, delete own, and rejection for others.

## TASK-11: Likes
- Status: done
- Role: Developer
- Branch: task/task-11-likes
- Goal: Likes on posts.
- Acceptance criteria:
  - [x] A signed-in user can like and unlike a post; each is a `POST`.
  - [x] A user can like a given post at most once (enforced by the database).
  - [x] The like count is shown on the post.
  - [x] Migration included; tests cover like, unlike, duplicate like.

## TASK-12: Synthetic seed data
- Status: done
- Role: Developer
- Branch: task/task-12-seed-data
- Goal: A management command that creates synthetic users, profiles, posts, comments, likes and friends for demos.
- Acceptance criteria:
  - [x] All generated data is synthetic; no real people or personal data.
  - [x] The command can be run twice without errors or duplicates.
  - [x] No superuser is created; no data files are committed.
  - [x] `README.md` documents the command.
  - [x] A test runs the command.

## TASK-13: Demo mode and deployment
- Status: done
- Role: Developer
- Branch: task/task-13-demo, task/task-13-deploy, task/task-13-demo-link, task/task-13-close
- Goal: Registration can be closed for a public demo, and the demo is deployed.
- Acceptance criteria:
  - [x] Registration is closed in production unless `DJANGO_REGISTRATION_OPEN` is `1`.
  - [x] The owner has chosen the hosting service and approved its dependencies.
  - [x] The demo is reachable and its data can be reset. Deployed and `demo` sign-in confirmed 2026-12-07; the reset steps are in `docs/DEPLOY.md` (the database removal itself has not been run on the live site).

## TASK-14: Visual polish and README screenshots
- Status: done
- Role: Designer
- Branch: task/task-14-polish
- Goal: Style the new pages and show them in the README.
- Acceptance criteria:
  - [x] Forms, buttons, posts, avatars and the People list follow `docs/DESIGN.md`.
  - [x] The scenarios pass at desktop and 375px width.
  - [x] `README.md` has screenshots and a feature list.

## TASK-15: Demo sign-in hint
- Status: done
- Role: Developer
- Branch: task/task-15-demo-hint, task/task-15-hint-lines
- Goal: A visitor of the public demo can sign in without asking the owner for the password.
- Acceptance criteria:
  - [x] With `DJANGO_SHOW_DEMO_LOGIN=1` the login page shows the `demo` sign-in; otherwise it shows nothing.
  - [x] The password is not stored in the repository.
