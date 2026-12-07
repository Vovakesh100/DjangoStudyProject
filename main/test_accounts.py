from django.contrib.auth.models import User
from django.test import override_settings
from django.urls import reverse

from .testing import PASSWORD, SecureTestCase


@override_settings(REGISTRATION_OPEN=True)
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

    def test_signed_in_user_is_sent_from_register_to_the_feed(self):
        self.client.force_login(User.objects.create_user('bob', password=PASSWORD))
        for response in (self.client.get(reverse('register')), self.register()):
            self.assertRedirects(response, reverse('index'), fetch_redirect_response=False)
        self.assertFalse(User.objects.filter(username='alice').exists())

    def test_login_and_logout(self):
        User.objects.create_user('alice', password=PASSWORD)
        response = self.client.post(reverse('login'),
                                    {'username': 'alice', 'password': PASSWORD})
        self.assertRedirects(response, reverse('index'), fetch_redirect_response=False)
        self.assertIn('_auth_user_id', self.client.session)
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('login'), fetch_redirect_response=False)
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_rejects_get(self):
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)

    def test_wrong_password_does_not_sign_in(self):
        User.objects.create_user('alice', password=PASSWORD)
        self.client.post(reverse('login'), {'username': 'alice', 'password': 'nope'})
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_anonymous_nav_on_every_page(self):
        for name in ('login', 'register'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, f'href="{reverse("login")}"')
                self.assertContains(response, f'href="{reverse("register")}"')
                self.assertNotContains(response, f'action="{reverse("logout")}"')

    def test_signed_in_nav_has_logout_post_form(self):
        self.client.force_login(User.objects.create_user('alice', password=PASSWORD))
        response = self.client.get(reverse('index'))
        self.assertContains(response, '<nav aria-label="Main">')
        self.assertContains(response, f'<a href="{reverse("index")}">Feed</a>')
        self.assertContains(response, f'<form method="post" action="{reverse("logout")}">')
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertNotContains(response, f'href="{reverse("login")}"')
        self.assertNotContains(response, f'href="{reverse("register")}"')


@override_settings(REGISTRATION_OPEN=False)
class ClosedRegistrationTests(SecureTestCase):
    def test_register_is_not_found_and_creates_no_user(self):
        data = {'username': 'alice', 'password1': PASSWORD, 'password2': PASSWORD}
        self.assertEqual(self.client.get(reverse('register')).status_code, 404)
        self.assertEqual(self.client.post(reverse('register'), data).status_code, 404)
        self.assertFalse(User.objects.exists())

    def test_login_page_has_no_register_link(self):
        response = self.client.get(reverse('login'))
        self.assertNotContains(response, f'href="{reverse("register")}"')
