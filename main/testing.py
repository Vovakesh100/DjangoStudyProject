from django.test import Client, TestCase

PASSWORD = 'Synthetic-pass-123'


class SecureClient(Client):
    def generic(self, *args, **kwargs):
        kwargs['secure'] = True
        return super().generic(*args, **kwargs)


class SecureTestCase(TestCase):
    client_class = SecureClient
