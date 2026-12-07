# User scenarios

Owner: Tech Lead. Scenarios the User follows in a browser and reports against in `docs/FEEDBACK.md`.

Entry format:

```
## SC-NN: <title>
- Page or feature: <URL or task ID>
- Steps:
  1. <step>
- Expected result: <text>
```

Scenarios are added when the matching task is done.

Scenarios that register users need registration open: `DJANGO_DEBUG=1` or `DJANGO_REGISTRATION_OPEN=1`.

## SC-01: Register, log out and log in
- Page or feature: `/accounts/register/`, `/accounts/login/` (TASK-05)
- Steps:
  1. Open `/accounts/register/`, enter a made-up username and the password `123` twice, and submit.
  2. Enter a strong made-up password twice and submit.
  3. Press "Log out" in the navigation.
  4. On the login page, enter the username with a wrong password, then with the right one.
- Expected result: step 1 shows password errors and creates no account. Step 2 signs you in and opens `/`, and the navigation shows "Log out" instead of "Login" and "Register". Step 3 opens the login page. In step 4 the wrong password shows an error and the right one opens `/`.

## SC-02: View and edit your profile
- Page or feature: `/users/<username>/`, `/profile/edit/` (TASK-06)
- Steps:
  1. Register two made-up users, then stay signed in as the second one.
  2. Press "My profile" in the navigation, then "Edit profile".
  3. Enter a made-up display name of two words, a bio and a city, and save.
  4. Open `/users/<first username>/`.
  5. Log out and open the same address.
- Expected result: step 3 opens your profile with the new text and an avatar with the two initials. Step 4 shows the other profile without an "Edit profile" link. Step 5 opens the login page.

## SC-03: Write, edit and delete a post
- Page or feature: `/users/<username>/`, `/posts/<id>/` (TASK-07)
- Steps:
  1. Register two made-up users, then stay signed in as the second one.
  2. Press "My profile", type two lines of made-up text and press "Publish".
  3. Press "Edit post", change the text and save.
  4. Log out, log in as the first user and open the address of that post.
  5. Log in again as the second user, press "Delete post", then "Yes, delete".
- Expected result: step 2 shows the post on your profile with both lines. Step 3 opens the post with the new text. Step 4 shows the post without "Edit post" or "Delete post". In step 5, "Delete post" only opens the confirmation; "Yes, delete" removes the post from your profile.

## SC-04: Send, accept and remove a friend request
- Page or feature: `/people/`, `/users/<username>/` (TASK-08)
- Steps:
  1. Register three made-up users, then stay signed in as the third one.
  2. Press "People" in the navigation and press "Add friend" next to the first and the second user.
  3. Press "Cancel request" next to the second user.
  4. Log out, log in as the first user, press "People" and press "Accept request".
  5. Open the profile of the third user and press "Remove friend".
- Expected result: step 2 shows "Friend request sent." next to both users, and you are not in the list. Step 3 shows "Add friend" again for the second user. Step 4 lists the request under "Friend requests", and accepting it shows "You are friends.". Step 5 stays on the profile and shows "Add friend".

## SC-05: Read the feed
- Page or feature: `/` (TASK-09)
- Steps:
  1. Register three made-up users and publish one post as each.
  2. Make the first and the third user friends, and send a request from the second user to the third without accepting it.
  3. Log in as the third user and press "Feed" in the navigation.
  4. Publish 20 more posts, open `/` and press "Next page", then "Previous page".
  5. Log out and open `/`.
- Expected result: step 3 shows the posts of the third and the first user, newest first, and not the second user's. Step 4 shows 20 posts per page and the links move between the two pages. Step 5 opens the login page. A user with no posts and no friends sees "Find people", which opens the People page.

## SC-06: Comment on a post and delete the comment
- Page or feature: `/posts/<id>/` (TASK-10)
- Steps:
  1. Register two made-up users and publish one post as the first.
  2. Log in as the second user, open the post, type a made-up comment and press "Add comment".
  3. Log in as the first user and open the same post.
  4. Log in as the second user again, open the post and press "Delete comment".
- Expected result: step 2 shows the comment under the post and "1 comment". Step 3 shows the comment without "Delete comment". Step 4 removes it and shows "0 comments".

## SC-07: Like and unlike a post
- Page or feature: `/`, `/users/<username>/`, `/posts/<id>/` (TASK-11)
- Steps:
  1. Register two made-up users and publish one post as the first.
  2. Log in as the second user, open the profile of the first and press "Like" under the post.
  3. Open the post and press "Unlike".
- Expected result: step 2 stays on the profile, shows "1 like" and the button now says "Unlike". Step 3 stays on the post page, shows "0 likes" and the button says "Like" again.

## SC-08: Fill the site with demo data
- Page or feature: `manage.py seed_demo`, `/`, `/people/` (TASK-12)
- Steps:
  1. Set `DJANGO_DEMO_PASSWORD` to a strong made-up password and run `python manage.py seed_demo` twice.
  2. Log in as `demo` with that password.
  3. Open the People page.
- Expected result: both runs succeed. Step 2 shows a feed of posts with likes and comments, none of them doubled. Step 3 shows one incoming friend request, several friends and at least one person you can add.

## SC-09: Close registration
- Page or feature: `/accounts/register/`, `/accounts/login/` (TASK-13)
- Steps:
  1. On the deployed HTTPS demo, with `DJANGO_REGISTRATION_OPEN` unset (locally the automated tests cover this: `runserver` has no HTTPS and debug mode keeps registration open).
  2. Open the login page.
  3. Open `/accounts/register/`.
- Expected result: step 2 shows no "Register" link and an existing account can still log in. Step 3 shows "Not Found".
