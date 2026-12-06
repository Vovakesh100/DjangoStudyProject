# Design: small social network (portfolio)

Date: 2026-12-07. Status: waiting for owner approval.

## Intent

The project was a minimal study exercise. The owner wants it in their portfolio, so it must show working, secure, tested Django code that a reviewer can try and read.

## Goals

- Finish TASK-05 to TASK-12 in `docs/TASKS.md`: accounts, profiles, posts, friends, feed, comments, likes, seed data.
- A live demo link.
- A README with screenshots.

## Non-goals and anti-goals

- No REST API, no JavaScript framework, no image uploads, no chat or notifications.
- Failure: features that look done but let one user change another user's data, or a demo that opens to an empty screen.

## Constraints

All rules in `CLAUDE.md` apply: security section, synthetic data only, approved dependencies, one task per branch and PR.

## Approaches

| Approach | Trade-off | Choice |
| --- | --- | --- |
| 1. Compact network, no friends, feed shows all posts | Fastest, less interesting access logic | |
| 2. The whole current plan, with friend requests | More work, shows relations and permissions | **Chosen by the owner** |
| 3. Approach 2 plus a REST API | Better for backend roles, needs Django REST Framework | |

## Decisions filling gaps in the task list (proposed, owner can change)

- Order: TASK-05 to TASK-12 as listed, then TASK-13 (live demo) and TASK-14 (README screenshots).
- One app, `main`; the default Django `User`; server-rendered templates; UI in English.
- `/` becomes the feed. Anonymous visitors are sent to login. The placeholder page `/new` and its tests are removed.
- Feed shows own and friends' posts (OQ-02, OQ-04: friendship is mutual).
- Any signed-in user can see any profile and its posts, and can comment on and like them. The feed filter is not a privacy rule.
- A "People" page lists users with the friend action for each. Without it nobody can send a request. Part of TASK-08.
- A post has its own page, where comments are shown and added.
- A pending request blocks a second one in either direction. Declining or removing deletes the record, so it can be sent again. Either friend can remove the friendship.
- Avatars are CSS initials (OQ-01, option 1).
- Models are registered in the Django admin.
- Seed users have unusable passwords, except one demo account whose password comes from an environment variable.

## Live demo (TASK-13)

Open registration on a public site would let real people store real data, which `CLAUDE.md` forbids without the owner's agreement. Proposal: registration is closed on the demo (environment setting), visitors use the demo account, and the data is reset by re-creating the database and running the seed command.

Visitors of a shared demo account can still write posts and comments, so the reset matters.

The hosting service and any new runtime dependency (for example a production server and static file serving) are chosen at the start of TASK-13 and need owner approval.

## Left to the builder

Model field names and limits, URL layout, view style, pagination, visual details within `docs/DESIGN.md`.
