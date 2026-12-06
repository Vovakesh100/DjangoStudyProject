# Social Network Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Finish TASK-05 to TASK-14 so the project is a small, tested social network ready for a portfolio.

**Architecture:** One Django app, `main`, server-rendered templates, the default `User`. Models go in `main/models.py`, forms in `main/forms.py`, function views in `main/views.py`. Every state change is a `POST` view guarded by `login_required` and an ownership filter in the query.

**Tech Stack:** Django 6.0.2, SQLite, Django templates, plain CSS. No new runtime dependency.

**Spec:** `docs/superpowers/specs/2026-12-07-social-network-design.md`. Also read `CLAUDE.md` and `docs/TASKS.md`.

## Global Constraints

- Rules in `CLAUDE.md` apply, including the whole Security section. Never weaken a setting to make a test pass.
- Only `Django==6.0.2` at runtime; `ruff` and `pip-audit` for development. Anything else needs owner approval.
- Synthetic data only. Commit messages, identifiers, UI text and docs are in English.
- No `|safe`, `mark_safe`, raw SQL, uploaded files or JavaScript framework.
- Every input goes through a Django form. Every state change is a `POST` with CSRF.
- One task per branch and PR; never push to `main`. Branch names are the ones in `docs/TASKS.md`. The PR that completes a task marks it `done` and adds its scenario to `docs/SCENARIOS.md`.
- Each action on another user's object that is not allowed returns **404** and changes nothing.

**Checks** (run from `ZeroCoder/`; "run the checks" below means all of these, all passing):

```bash
set -a; source .env; set +a
export DJANGO_DEBUG=0 DJANGO_ALLOWED_HOSTS=localhost
../.venv/bin/python manage.py makemigrations --check --dry-run
../.venv/bin/python manage.py test
../.venv/bin/ruff check .
../.venv/bin/python manage.py check --deploy   # only security.W021 is expected
```

Baseline on 2026-12-07: 17 tests pass (Python 3.13.5).

## Review Focus

1. A `next` value pointing to another site on like/unlike: redirect stays on this site. (Task 7)
2. `GET` on any action URL: 405, nothing changes. (Tasks 3, 4, 6, 7)
3. A `POST` without a CSRF token: 403. (Task 3)
4. A post or comment of only spaces: form error, nothing saved. (Tasks 3, 6)
5. A stale friend button (accepting a request that was cancelled): 404, no friendship appears. (Task 4)

## Files

| File | Holds |
| --- | --- |
| `main/models.py` | `Profile`, `Post`, `Friendship`, `Comment`, `Like` |
| `main/forms.py` | `ProfileForm`, `PostForm`, `CommentForm` |
| `main/views.py`, `main/urls.py`, `main/admin.py` | views, routes, admin registration of each new model |
| `main/testing.py` | shared test base |
| `main/test_<feature>.py` | one test file per task |
| `main/templates/main/`, `main/templates/registration/` | pages; `_post.html` is the shared post block |
| `main/management/commands/seed_demo.py` | demo data |

---

### Task 0: Record the decisions (branch `task/docs-social-plan`)

**Files:** Modify `CLAUDE.md` (Current state only), `docs/TASKS.md`, `docs/OPEN-QUESTIONS.md`; add the spec and this plan.

- [ ] Rewrite "Current state" to match the code: settings hardened, one title per page, tests exist, design applied, no models yet.
- [ ] In `docs/TASKS.md`: add to TASK-08 "a People page lists users with the friend action"; add to TASK-09 "`/` is the feed, `/new` is removed"; add TASK-13 "Demo mode and deployment" (`task/task-13-demo`) and TASK-14 "Visual polish and README screenshots" (`task/task-14-polish`), both `todo`.
- [ ] Mark OQ-01 to OQ-04 answered with option 1 (owner approved the design, 2026-12-07). Add `requirements-dev.txt` with exact pins of `ruff` and `pip-audit` (OQ-03), using the versions `pip install` resolves, and mention it in `README.md`.
- [ ] Run the checks, commit `docs: record social network design and plan`, open the PR.

---

### Task 1: Accounts (TASK-05)

**Files:** Create `main/testing.py`, `main/test_accounts.py`, `main/templates/registration/login.html`, `main/templates/main/register.html`. Modify `main/views.py`, `main/urls.py`, `main/templates/main/nav.html`, `ZeroCoder/settings.py`.

**Interfaces:**
- Produces: URL names `register` (`/accounts/register/`), `login` (`/accounts/login/`), `logout` (`/accounts/logout/`). Settings `LOGIN_URL='login'`, `LOGIN_REDIRECT_URL='index'`, `LOGOUT_REDIRECT_URL='login'`. `main.testing.SecureTestCase`.

- [ ] **Step 1: Test base** in `main/testing.py`:

```python
from django.test import Client, TestCase

PASSWORD = 'Synthetic-pass-123'


class SecureClient(Client):
    def generic(self, *args, **kwargs):
        kwargs['secure'] = True
        return super().generic(*args, **kwargs)


class SecureTestCase(TestCase):
    client_class = SecureClient
```

- [ ] **Step 2: Failing tests** in `main/test_accounts.py`:

```python
class AccountTests(SecureTestCase):
    def register(self, **changes):
        data = {'username': 'alice', 'password1': PASSWORD, 'password2': PASSWORD} | changes
        return self.client.post(reverse('register'), data)

    def test_register_creates_user_and_signs_in(self):
        self.assertRedirects(self.register(), reverse('index'), fetch_redirect_response=False)
        self.assertIn('_auth_user_id', self.client.session)

    def test_weak_password_is_rejected(self):
        self.assertEqual(self.register(password1='123', password2='123').status_code, 200)
        self.assertFalse(User.objects.exists())

    def test_login_and_logout(self):
        User.objects.create_user('alice', password=PASSWORD)
        self.client.post(reverse('login'), {'username': 'alice', 'password': PASSWORD})
        self.assertIn('_auth_user_id', self.client.session)
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_rejects_get(self):
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)

    def test_wrong_password_does_not_sign_in(self):
        User.objects.create_user('alice', password=PASSWORD)
        self.client.post(reverse('login'), {'username': 'alice', 'password': 'nope'})
        self.assertNotIn('_auth_user_id', self.client.session)
```

- [ ] **Step 3:** Run `manage.py test main.test_accounts`. Expected: FAIL, `NoReverseMatch`.
- [ ] **Step 4: Implement** `register(request)` with `UserCreationForm` and `login()`; use `LoginView` and `LogoutView` from `django.contrib.auth`. Nav shows Login and Register to anonymous visitors, and a logout `POST` form to signed-in users.
- [ ] **Step 5:** Run the checks, commit `feat: add registration, login and logout`, open the PR.

---

### Task 2: Profile (TASK-06)

**Files:** Create `main/forms.py`, `main/test_profiles.py`, `main/templates/main/profile.html`, `profile_edit.html`. Modify models, views, urls, admin, nav; add a migration.

**Interfaces:**
- Produces: `Profile(user=OneToOneField(related_name='profile'), display_name: CharField(50, blank), bio: CharField(300, blank), city: CharField(100, blank))`; URL names `profile` (`/users/<str:username>/`), `profile_edit` (`/profile/edit/`).

- [ ] **Step 1: Failing tests** (`setUp` creates `alice` and `bob`, signs in `alice`):

```python
    def test_new_user_gets_profile(self):
        self.assertTrue(Profile.objects.filter(user=self.alice).exists())

    def test_profile_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('profile', args=['bob']))
        self.assertEqual(response.status_code, 302)

    def test_edit_changes_only_own_profile(self):
        self.client.post(reverse('profile_edit'), {'bio': 'Hello', 'user': self.bob.pk})
        self.assertEqual(Profile.objects.get(user=self.alice).bio, 'Hello')
        self.assertEqual(Profile.objects.get(user=self.bob).bio, '')

    def test_post_to_another_profile_is_rejected(self):
        response = self.client.post(reverse('profile', args=['bob']), {'bio': 'x'})
        self.assertEqual(response.status_code, 405)
        self.assertEqual(Profile.objects.get(user=self.bob).bio, '')
```

- [ ] **Step 2:** Run; expected FAIL (import error).
- [ ] **Step 3: Implement** the model, a `post_save` receiver on `User`, a data migration that creates profiles for existing users, `ProfileForm` (the three fields only), and the two views. The profile page shows a CSS initials avatar.
- [ ] **Step 4:** Run the checks, commit `feat: add user profiles`, open the PR.

---

### Task 3: Posts (TASK-07)

**Files:** Create `main/test_posts.py`, templates `_post.html`, `post_detail.html`, `post_form.html`. Modify models, forms, views, urls, admin, `profile.html`; add a migration.

**Interfaces:**
- Produces: `Post(author=FK(User, related_name='posts'), text=TextField(max_length=2000), created_at=auto_now_add)`, ordering `('-created_at', '-id')`; `PostForm`; URL names `post_create` (`/posts/new/`), `post_detail` (`/posts/<int:pk>/`), `post_edit` (`.../edit/`), `post_delete` (`.../delete/`). `_post.html` renders a `post` variable. A user's profile lists their posts; their own profile has the new-post form.

- [ ] **Step 1: Failing tests** (`alice` signed in, `self.post` written by `bob`):

```python
    def test_create(self):
        self.client.post(reverse('post_create'), {'text': 'Hi'})
        self.assertTrue(Post.objects.filter(author=self.alice, text='Hi').exists())

    def test_blank_text_is_rejected(self):
        self.client.post(reverse('post_create'), {'text': '   '})
        self.assertEqual(Post.objects.count(), 1)

    def test_author_can_edit_and_delete(self):
        own = Post.objects.create(author=self.alice, text='a')
        self.client.post(reverse('post_edit', args=[own.pk]), {'text': 'b'})
        own.refresh_from_db()
        self.assertEqual(own.text, 'b')
        self.client.post(reverse('post_delete', args=[own.pk]))
        self.assertFalse(Post.objects.filter(pk=own.pk).exists())

    def test_others_cannot_edit_or_delete(self):
        for name in ('post_edit', 'post_delete'):
            response = self.client.post(reverse(name, args=[self.post.pk]), {'text': 'x'})
            self.assertEqual(response.status_code, 404)
        self.assertEqual(Post.objects.get(pk=self.post.pk).text, self.post.text)

    def test_delete_rejects_get(self):
        own = Post.objects.create(author=self.alice, text='a')
        self.assertEqual(self.client.get(reverse('post_delete', args=[own.pk])).status_code, 405)

    def test_text_is_escaped(self):
        post = Post.objects.create(author=self.bob, text='<script>x</script>')
        response = self.client.get(reverse('post_detail', args=[post.pk]))
        self.assertNotContains(response, '<script>x')

    def test_post_without_csrf_token_is_rejected(self):
        client = SecureClient(enforce_csrf_checks=True)
        client.force_login(self.alice)
        self.assertEqual(client.post(reverse('post_create'), {'text': 'x'}).status_code, 403)
```

- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement.** Edit and delete load with `get_object_or_404(Post, pk=pk, author=request.user)`.
- [ ] **Step 4:** Run the checks, commit `feat: add posts`, open the PR.

---

### Task 4: Friends and People page (TASK-08)

**Files:** Create `main/test_friends.py`, `main/templates/main/people.html`. Modify models, views, urls, admin, nav, `profile.html`; add a migration.

**Interfaces:**
- Produces: `Friendship(from_user, to_user, accepted=False, created_at)`; `Friendship.between(a, b) -> QuerySet` (either direction); `friend_ids(user) -> set[int]` in `models.py` (accepted only). URL names `people` (`/people/`), `friend_request`, `friend_accept`, `friend_decline`, `friend_remove` (`/friends/<str:username>/<action>/`).
- Rules: a database `UniqueConstraint` on `(Least(from_user, to_user), Greatest(from_user, to_user))` and a `CheckConstraint` forbidding self-requests. `remove` deletes a friendship or the sender's own pending request. `accept` and `decline` act only on a pending request sent **to** `request.user`. People excludes yourself, staff and inactive users, and also lists incoming requests.

- [ ] **Step 1: Failing tests** (`alice` signed in; `act(name, username)` posts to the action URL):

```python
    def test_request_accept_remove(self):
        self.act('friend_request', 'bob')
        self.client.force_login(self.bob)
        self.act('friend_accept', 'alice')
        self.assertEqual(friend_ids(self.alice), {self.bob.pk})
        self.act('friend_remove', 'alice')
        self.assertFalse(Friendship.objects.exists())

    def test_decline_deletes_request(self):
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        self.act('friend_decline', 'bob')
        self.assertFalse(Friendship.objects.exists())

    def test_no_self_or_duplicate_request(self):
        self.act('friend_request', 'alice')
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        self.act('friend_request', 'bob')
        self.assertEqual(Friendship.objects.count(), 1)

    def test_database_blocks_reverse_duplicate(self):
        Friendship.objects.create(from_user=self.alice, to_user=self.bob)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Friendship.objects.create(from_user=self.bob, to_user=self.alice)

    def test_sender_cannot_accept_own_request(self):
        self.act('friend_request', 'bob')
        self.assertEqual(self.act('friend_accept', 'bob').status_code, 404)
        self.assertEqual(friend_ids(self.alice), set())

    def test_accepting_cancelled_request_is_404(self):
        self.assertEqual(self.act('friend_accept', 'bob').status_code, 404)
        self.assertFalse(Friendship.objects.exists())

    def test_actions_reject_get(self):
        for name in ('friend_request', 'friend_accept', 'friend_decline', 'friend_remove'):
            self.assertEqual(self.client.get(reverse(name, args=['bob'])).status_code, 405)
```

- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement.** A self or duplicate request redirects back without creating anything.
- [ ] **Step 4:** Run the checks, commit `feat: add friend requests and people page`, open the PR.

---

### Task 5: Feed (TASK-09)

**Files:** Create `main/test_feed.py`, `main/templates/main/feed.html`. Modify views, urls, nav, `ZeroCoder/tests.py`. Delete `main/tests.py`, `index.html`, `new.html`.

**Interfaces:**
- Consumes: `friend_ids(user)`, `PostForm`, `_post.html`.
- Produces: URL name `index` (`/`) is the feed, 20 posts per page, with the new-post form. Context key `page_obj`.

- [ ] **Step 1: Failing tests** (`alice` signed in; `bob` is a friend, `carol` is not):

```python
    def test_shows_own_and_friends_newest_first(self):
        first = Post.objects.create(author=self.alice, text='first')
        second = Post.objects.create(author=self.bob, text='second')
        Post.objects.create(author=self.carol, text='hidden')
        response = self.client.get(reverse('index'))
        self.assertEqual(list(response.context['page_obj']), [second, first])

    def test_pending_request_does_not_open_feed(self):
        Friendship.objects.create(from_user=self.carol, to_user=self.alice)
        Post.objects.create(author=self.carol, text='hidden')
        self.assertNotContains(self.client.get(reverse('index')), 'hidden')

    def test_anonymous_is_redirected(self):
        self.client.logout()
        response = self.client.get(reverse('index'))
        self.assertRedirects(response, '/accounts/login/?next=/', fetch_redirect_response=False)
```

- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement** with `Paginator` and `select_related('author__profile')`. An empty feed links to People. In `ZeroCoder/tests.py`, change both requests in `REQUEST_SCRIPT` from `'/'` to `'/accounts/login/'`, since `/` now redirects.
- [ ] **Step 4:** Run the checks, commit `feat: make the home page a friends feed`, open the PR.

---

### Task 6: Comments (TASK-10)

**Files:** Create `main/test_comments.py`. Modify models, forms, views, urls, admin, `post_detail.html`, `_post.html`; add a migration.

**Interfaces:**
- Produces: `Comment(post=FK(Post, related_name='comments'), author, text=CharField(500), created_at)`, oldest first; `CommentForm`; URL names `comment_create` (`/posts/<int:pk>/comments/`), `comment_delete` (`/comments/<int:pk>/delete/`).

- [ ] **Step 1: Failing tests:** `test_add_comment` (any signed-in user, saved with that author); `test_blank_comment_is_rejected` (`'   '` creates nothing); `test_delete_own`; `test_delete_others_is_404` (including the post's author deleting someone else's comment; comment still exists); `test_actions_reject_get` (405 for both); `test_text_is_escaped` (`assertNotContains(response, '<script>x')`).
- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement**; `_post.html` shows the comment count.
- [ ] **Step 4:** Run the checks, commit `feat: add comments`, open the PR.

---

### Task 7: Likes (TASK-11)

**Files:** Create `main/test_likes.py`. Modify models, views, urls, admin, `_post.html`; add a migration.

**Interfaces:**
- Produces: `Like(post=FK(Post, related_name='likes'), user)` with a `UniqueConstraint(post, user)`; URL names `post_like`, `post_unlike` (`/posts/<int:pk>/like/`, `.../unlike/`). Both redirect to the `next` field when `url_has_allowed_host_and_scheme` accepts it, otherwise to `post_detail`.

- [ ] **Step 1: Failing tests:** `test_like_twice_counts_once`; `test_unlike`; `test_database_blocks_duplicate` (`IntegrityError`); `test_actions_reject_get`; `test_count_is_shown`; and:

```python
    def test_external_next_is_ignored(self):
        response = self.client.post(reverse('post_like', args=[self.post.pk]),
                                    {'next': 'https://evil.example/'})
        self.assertRedirects(response, reverse('post_detail', args=[self.post.pk]),
                             fetch_redirect_response=False)
```

- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement** with `get_or_create`. Counts come from `annotate(..., distinct=True)` so likes and comments do not multiply each other; add a test with 2 likes and 3 comments showing 2 and 3.
- [ ] **Step 4:** Run the checks, commit `feat: add likes`, open the PR.

---

### Task 8: Seed data (TASK-12)

**Files:** Create `main/management/__init__.py`, `main/management/commands/__init__.py`, `seed_demo.py`, `main/test_seed.py`. Modify `README.md`, `.env.example`.

**Interfaces:**
- Produces: `manage.py seed_demo`. Reads `DJANGO_DEMO_PASSWORD`. Creates `demo` plus at least 5 invented users with profiles, posts, comments, likes, accepted friendships with `demo`, and one pending request to `demo`.

- [ ] **Step 1: Failing tests:** running twice leaves the counts of `User`, `Post`, `Comment`, `Like`, `Friendship` equal to one run; no user is staff or superuser; only `demo` has a usable password; the demo feed is not empty; with the variable unset, or a password the validators reject, `CommandError` and nothing is created.
- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement** with `get_or_create`, inside one transaction, calling `validate_password`.
- [ ] **Step 4:** Run the checks, commit `feat: add synthetic demo data command`, open the PR.

---

### Task 9: Demo mode and deployment (TASK-13)

**Files:** Modify `ZeroCoder/settings.py`, views, nav, `login.html`, `main/test_accounts.py`, `README.md`, `.env.example`.

**Interfaces:**
- Produces: `settings.REGISTRATION_OPEN = DEBUG or os.environ.get('DJANGO_REGISTRATION_OPEN') == '1'` (closed by default in production).

- [ ] **Step 1: Failing test:** with `override_settings(REGISTRATION_OPEN=False)`, `GET` and `POST` on `register` return 404, no user is created, and the login page has no register link. Put `@override_settings(REGISTRATION_OPEN=True)` on `AccountTests`.
- [ ] **Step 2:** Run; expected FAIL.
- [ ] **Step 3: Implement**, run the checks and `pip-audit -r requirements.txt`, commit `feat: allow registration to be closed`.
- [ ] **Step 4: STOP and ask the owner** which hosting service to use. Record the question in `docs/OPEN-QUESTIONS.md` with 2 or 3 options, their cost, the new dependencies each needs, and how the data is reset. Creating accounts and entering secrets is the owner's job. Deployment gets its own short plan after the answer.

---

### Task 10: Visual polish and screenshots (TASK-14)

**Files:** Modify `main/static/main/css/main.css`, template class names, `docs/DESIGN.md`, `README.md`; add `docs/screenshots/`.

- [ ] Designer styles forms, buttons, post cards, avatars and the People list with the existing CSS tokens; focus visible and text contrast at least 4.5:1.
- [ ] Seed the database, follow every scenario in `docs/SCENARIOS.md` in a browser at desktop and 375px width, and record problems in `docs/FEEDBACK.md`.
- [ ] Fix what is found (code fixes get their own task and test).
- [ ] Add screenshots of the feed, a profile and the People page, and a short feature list, to `README.md`.
- [ ] Run the checks, commit `docs: polish UI and add screenshots`, open the PR.
