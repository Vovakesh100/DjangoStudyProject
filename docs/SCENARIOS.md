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

## SC-01: Register, log out and log in
- Page or feature: `/accounts/register/`, `/accounts/login/` (TASK-05)
- Steps:
  1. Open `/accounts/register/`, enter a made-up username and the password `123` twice, and submit.
  2. Enter a strong made-up password twice and submit.
  3. Press "Log out" in the navigation.
  4. On the login page, enter the username with a wrong password, then with the right one.
- Expected result: step 1 shows password errors and creates no account. Step 2 signs you in and opens `/`, and the navigation shows "Log out" instead of "Login" and "Register". Step 3 opens the login page. In step 4 the wrong password shows an error and the right one opens `/`.
