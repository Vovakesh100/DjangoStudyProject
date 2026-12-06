from django.conf import settings


def registration(request):
    return {'registration_open': settings.REGISTRATION_OPEN}
