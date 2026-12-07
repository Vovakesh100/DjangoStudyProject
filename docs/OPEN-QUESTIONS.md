# Open questions

Owner: Tech Lead. Questions that `CLAUDE.md` and the task description do not answer.

The Tech Lead answers a question itself when the answer is in `CLAUDE.md`. The owner is asked only in the cases listed in "Stop and ask the owner" in `CLAUDE.md`. Work continues on other tasks while a question is open.

Entry format:

```
## OQ-NN: <question>
- Status: open | answered
- Needs owner: yes | no
- Options:
  1. <option>
  2. <option>
- Recommendation: <option and why>
- Answer: <text, who answered, date>
```

---

## OQ-01: How are profile pictures handled?
- Status: answered
- Needs owner: yes (a new dependency, Pillow, is required for image uploads; "Stop and ask" case 1)
- Options:
  1. No uploaded images. Use a generated initials avatar made with CSS.
  2. Add Pillow and allow image uploads with server-side type and size checks.
  3. Use pre-made synthetic SVG avatars chosen from a fixed set.
- Recommendation: Option 1 for now. It needs no dependency, keeps the data synthetic and can be changed later. TASK-06 is written without an image field.
- Answer: Option 1. Owner approved the design, 2026-12-07.

## OQ-02: What does the feed show?
- Status: answered
- Needs owner: no
- Options:
  1. Posts from the user and their friends only.
  2. All posts from all users.
- Recommendation: Option 1. It matches the friends feature in `CLAUDE.md` and keeps TASK-09 after TASK-08.
- Answer: Option 1. Owner approved the design, 2026-12-07.

## OQ-03: Where are development dependencies recorded?
- Status: answered
- Needs owner: no
- Options:
  1. A separate `requirements-dev.txt` with pinned `ruff` and `pip-audit`, plus a `[tool.ruff]` config.
  2. Add them to `requirements.txt`.
- Recommendation: Option 1. `CLAUDE.md` marks them as development only, so runtime installs stay minimal. Both tools are already approved; only the file is new. This will be done in TASK-01 together with the README update, since `ruff check .` is a required check.
- Answer: Option 1. Owner approved the design, 2026-12-07.

## OQ-04: Are friend relations mutual?
- Status: answered
- Needs owner: no
- Options:
  1. Mutual: a request must be accepted by the recipient (as in TASK-08).
  2. One-way following without acceptance.
- Recommendation: Option 1. The task list calls the feature "friends" and TASK-08 is written that way.
- Answer: Option 1. Owner approved the design, 2026-12-07.

## OQ-05: What happens to the old `boat.jpg` photo?
- Status: answered (accepted autonomously); owner may overrule
- Needs owner: yes ("Stop and ask" case 3: it may show real people)
- Options:
  1. Remove the file and do not use any photo (CSS-only design).
  2. Keep it and find its source and licence.
  3. Replace it with a CC0 or public-domain image recorded in `docs/ASSETS.md`.
- Recommendation: Option 1. The photo shows people, its licence is unknown, and the design does not need it.
- Answer: Accepted autonomously (option 1) in TASK-04. The file was removed from the working tree and is still in git history. If the owner wants the photo back or wants history rewritten, that is the owner's decision.

## OQ-06: Figma reference for the design
- Status: answered (accepted autonomously)
- Needs owner: no
- Options:
  1. Decide the palette, type and spacing from the accessibility requirements.
  2. Wait for a Figma file.
- Recommendation: Option 1. No Figma link exists in the repository.
- Answer: Accepted autonomously (option 1) in TASK-04. Decisions are in `docs/DESIGN.md` and can be aligned with Figma later.


## OQ-07: Where is the live demo hosted?
- Status: answered
- Needs owner: yes (new dependencies, a hosting account and secrets)
- Options (prices and limits must be checked on the provider's site before choosing):
  1. PythonAnywhere. Free tier at the time of writing, keeps the SQLite file, provides HTTPS and serves static files, so no new runtime dependency. Data reset: delete `db.sqlite3`, run `migrate` and `seed_demo`.
  2. Render or a similar platform. Needs a production server and static file serving (`gunicorn`, `whitenoise`). A free instance does not keep local files, so the data resets on restart and must be seeded at start.
  3. A small VPS. Paid, most setup work (web server, certificate, updates), full control.
- Recommendation: Option 1. It needs the least code and no new dependency.
- Also decide before going public: there is no rate limit on login.
- Answer: Option 1, PythonAnywhere (owner, 2026-12-07). Steps are in `docs/DEPLOY.md`. No login rate limit (Tech Lead): on the demo only `demo` can log in, its password is meant to be shared, and there is no staff account, so guessing a password gains nothing. Revisit if registration opens or real accounts appear.
