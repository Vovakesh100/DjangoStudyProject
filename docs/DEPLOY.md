# Deploying the demo to PythonAnywhere

The owner does these steps: they need an account and secrets. Replace `YOURNAME` with the PythonAnywhere username everywhere. Provider limits below were checked on 2026-12-07.

## 1. Account

Create a free "Beginner" account at https://www.pythonanywhere.com/ . It gives one web app at `YOURNAME.pythonanywhere.com`. The username becomes part of the public address.

## 2. Code and virtualenv

Open a Bash console:

```bash
git clone https://github.com/Vovakesh100/DjangoStudyProject.git
cd DjangoStudyProject
mkvirtualenv --python=python3.13 djsocial
pip install -r requirements.txt
```

## 3. Variables

```bash
printf "DJANGO_SECRET_KEY=%s\nDJANGO_ALLOWED_HOSTS=YOURNAME.pythonanywhere.com\nDJANGO_DEMO_PASSWORD=\n" "$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" > .env
chmod 600 .env
nano .env
```

In `nano`, type the demo password after `DJANGO_DEMO_PASSWORD=`, inside single quotes. Visitors will see this password, so use one that you use nowhere else.

Do not set `DJANGO_DEBUG` or `DJANGO_REGISTRATION_OPEN`.

To show the `demo` sign-in on the login page, so that visitors need no message from you:

```bash
echo 'DJANGO_SHOW_DEMO_LOGIN=1' >> .env
```

The page reads the password from `.env`. After changing the password, run `seed_demo` and press "Reload", otherwise the page and the account disagree.

## 4. Database and static files

```bash
set -a; source .env; set +a
python manage.py migrate
python manage.py seed_demo
python manage.py collectstatic --noinput
```

Do not run `createsuperuser`.

## 5. Web app

On the "Web" tab choose "Add a new web app", then "Manual configuration" (not "Django"), then Python 3.13. Set:

- Source code: `/home/YOURNAME/DjangoStudyProject`
- Virtualenv: `djsocial`
- Static files: URL `/static/`, directory `/home/YOURNAME/DjangoStudyProject/staticfiles`
- Force HTTPS: on

Open the WSGI configuration file from the same tab and replace its whole content with:

```python
import os
import shlex
import sys
from pathlib import Path

project = Path('/home/YOURNAME/DjangoStudyProject')
sys.path.insert(0, str(project))

# shlex reads the quotes in .env the same way the shell does.
for item in shlex.split((project / '.env').read_text(), comments=True):
    key, _, value = item.partition('=')
    os.environ[key] = value

os.environ['DJANGO_SETTINGS_MODULE'] = 'ZeroCoder.settings'

from django.core.wsgi import get_wsgi_application

application = get_wsgi_application()
```

Press "Reload".

## 6. Check

- `https://YOURNAME.pythonanywhere.com/` shows the login page with styles.
- Logging in as `demo` shows the feed; writing a post and liking one work.
- `/accounts/register/` returns "Not Found".

If the browser reports too many redirects, or a form fails the CSRF check, Django is not seeing the request as HTTPS. Do not turn off any security setting: this needs a code change (`SECURE_PROXY_SSL_HEADER`).

If the page shows "Something went wrong", read the error log linked on the "Web" tab.

## Upkeep

- The free web app stops unless you press "Run until 1 month from today" on the "Web" tab. Log in about once a month.
- Free accounts have no scheduled tasks, so the data is reset by hand.

Reset (removes everything visitors wrote):

```bash
cd ~/DjangoStudyProject && workon djsocial
set -a; source .env; set +a
rm db.sqlite3
python manage.py migrate
python manage.py seed_demo
```

Then press "Reload".

Update after a merge to `main`:

```bash
cd ~/DjangoStudyProject && workon djsocial
git pull
pip install -r requirements.txt
set -a; source .env; set +a
python manage.py migrate
python manage.py collectstatic --noinput
```

Then press "Reload".
