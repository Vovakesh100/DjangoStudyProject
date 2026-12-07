from django.conf import settings


def registration(request):
    return {
        'registration_open': settings.REGISTRATION_OPEN,
        'demo_login_password': settings.DEMO_LOGIN_PASSWORD,
    }
