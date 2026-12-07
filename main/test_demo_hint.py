from django.test import override_settings
from django.urls import reverse

from .testing import SecureTestCase


class DemoLoginHintTests(SecureTestCase):
    @override_settings(DEMO_LOGIN_PASSWORD='invented-<hint>-value')
    def test_login_page_shows_the_demo_sign_in_when_enabled(self):
        response = self.client.get(reverse('login'))
        self.assertContains(response, 'Try the demo')
        self.assertContains(response, 'Username: <code>demo</code>')
        self.assertContains(response, 'Password: <code>invented-&lt;hint&gt;-value</code>')

    @override_settings(DEMO_LOGIN_PASSWORD='')
    def test_login_page_has_no_hint_by_default(self):
        self.assertNotContains(self.client.get(reverse('login')), 'Try the demo')
