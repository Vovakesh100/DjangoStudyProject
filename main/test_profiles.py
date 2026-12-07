from importlib import import_module

from django.apps import apps
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Profile
from .testing import PASSWORD, SecureTestCase


class ProfileTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.bob = User.objects.create_user('bob', password=PASSWORD)
        self.client.force_login(self.alice)

    def test_new_user_gets_profile(self):
        self.assertTrue(Profile.objects.filter(user=self.alice).exists())

    def test_profile_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse('profile', args=['bob']))
        self.assertEqual(response.status_code, 302)

    def test_edit_changes_only_own_profile(self):
        self.client.post(reverse('profile_edit'), {'bio': 'Hello', 'user': self.bob.pk})
        self.assertEqual(Profile.objects.get(user=self.alice).bio, 'Hello')
        self.assertEqual(Profile.objects.get(user=self.bob).bio, '')

    def test_post_to_another_profile_is_rejected(self):
        response = self.client.post(reverse('profile', args=['bob']), {'bio': 'x'})
        self.assertEqual(response.status_code, 405)
        self.assertEqual(Profile.objects.get(user=self.bob).bio, '')

    def test_profile_page_shows_escaped_fields_and_initials(self):
        Profile.objects.filter(user=self.bob).update(
            display_name='Bob Example', bio='<script>x</script>', city='Testville')
        response = self.client.get(reverse('profile', args=['bob']))
        self.assertContains(response, 'Bob Example')
        self.assertContains(response, 'Testville')
        self.assertContains(response, '&lt;script&gt;x&lt;/script&gt;')
        self.assertContains(response, '<span class="avatar" aria-hidden="true">BE</span>')
        self.assertNotContains(response, f'href="{reverse("profile_edit")}"')

    def test_own_profile_has_edit_link_and_initial_from_username(self):
        response = self.client.get(reverse('profile', args=['alice']))
        self.assertContains(response, f'href="{reverse("profile_edit")}"')
        self.assertContains(response, '<span class="avatar" aria-hidden="true">A</span>')

    def test_unknown_profile_is_404(self):
        response = self.client.get(reverse('profile', args=['nobody']))
        self.assertEqual(response.status_code, 404)

    def test_edit_requires_login(self):
        self.client.logout()
        response = self.client.post(reverse('profile_edit'), {'bio': 'x'})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Profile.objects.exclude(bio='').exists())

    def test_too_long_input_is_rejected(self):
        response = self.client.post(reverse('profile_edit'), {'bio': 'x' * 301})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Profile.objects.get(user=self.alice).bio, '')

    def test_edit_recreates_a_deleted_profile(self):
        Profile.objects.filter(user=self.alice).delete()
        self.assertEqual(self.client.get(reverse('profile_edit')).status_code, 200)
        self.client.post(reverse('profile_edit'), {'bio': 'Back'})
        self.assertEqual(Profile.objects.get(user=self.alice).bio, 'Back')

    def test_crlf_bio_at_the_limit_is_accepted(self):
        self.client.post(reverse('profile_edit'), {'bio': 'x' * 298 + '\r\ny'})
        self.assertEqual(Profile.objects.get(user=self.alice).bio, 'x' * 298 + '\ny')

    def test_nav_links_to_own_profile(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, f'href="{reverse("profile", args=["alice"])}"')

    def test_profile_page_works_without_a_row_and_creates_none(self):
        Profile.objects.filter(user=self.alice).delete()
        response = self.client.get(reverse('profile', args=['alice']))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Profile.objects.filter(user=self.alice).exists())

    def test_bio_is_a_textarea_and_keeps_its_lines(self):
        self.assertContains(self.client.get(reverse('profile_edit')), '<textarea name="bio"')
        Profile.objects.filter(user=self.alice).update(bio='one\ntwo')
        response = self.client.get(reverse('profile', args=['alice']))
        self.assertContains(response, 'one<br>two')

    def test_migration_creates_missing_profiles(self):
        Profile.objects.filter(user=self.bob).delete()
        migration = import_module('main.migrations.0002_create_missing_profiles')
        migration.create_missing_profiles(apps, None)
        self.assertEqual(Profile.objects.count(), 2)
