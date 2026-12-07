from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.urls import reverse

from .models import Friendship, friend_ids
from .testing import PASSWORD, SecureTestCase

ACTIONS = ('friend_request', 'friend_accept', 'friend_decline', 'friend_remove')


class FriendTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.bob = User.objects.create_user('bob', password=PASSWORD)
        self.client.force_login(self.alice)

    def act(self, name, username, **extra):
        return self.client.post(reverse(name, args=[username]), **extra)

    def test_request_accept_remove(self):
        self.act('friend_request', 'bob')
        self.client.force_login(self.bob)
        self.act('friend_accept', 'alice')
        self.assertEqual(friend_ids(self.alice), {self.bob.pk})
        self.act('friend_remove', 'alice')
        self.assertFalse(Friendship.objects.exists())

    def test_decline_deletes_request(self):
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        self.act('friend_decline', 'bob')
        self.assertFalse(Friendship.objects.exists())

    def test_no_self_or_duplicate_request(self):
        self.act('friend_request', 'alice')
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        self.act('friend_request', 'bob')
        self.assertEqual(Friendship.objects.count(), 1)

    def test_database_blocks_reverse_duplicate(self):
        Friendship.objects.create(from_user=self.alice, to_user=self.bob)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Friendship.objects.create(from_user=self.bob, to_user=self.alice)

    def test_database_blocks_self_request(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Friendship.objects.create(from_user=self.alice, to_user=self.alice)

    def test_sender_cannot_accept_own_request(self):
        self.act('friend_request', 'bob')
        self.assertEqual(self.act('friend_accept', 'bob').status_code, 404)
        self.assertEqual(friend_ids(self.alice), set())

    def test_sender_cannot_decline_own_request(self):
        self.act('friend_request', 'bob')
        self.assertEqual(self.act('friend_decline', 'bob').status_code, 404)
        self.assertTrue(Friendship.objects.exists())

    def test_accepting_cancelled_request_is_404(self):
        self.assertEqual(self.act('friend_accept', 'bob').status_code, 404)
        self.assertFalse(Friendship.objects.exists())

    def test_answering_an_accepted_request_is_404_and_keeps_it(self):
        Friendship.objects.create(from_user=self.bob, to_user=self.alice, accepted=True)
        for name in ('friend_accept', 'friend_decline'):
            self.assertEqual(self.act(name, 'bob').status_code, 404)
        self.assertTrue(Friendship.objects.get().accepted)

    def test_sender_can_cancel_but_recipient_cannot_remove_pending(self):
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        self.assertEqual(self.act('friend_remove', 'bob').status_code, 404)
        self.assertTrue(Friendship.objects.exists())
        self.client.force_login(self.bob)
        self.act('friend_remove', 'alice')
        self.assertFalse(Friendship.objects.exists())

    def test_third_user_cannot_touch_others_relation(self):
        Friendship.objects.create(from_user=self.alice, to_user=self.bob)
        self.client.force_login(User.objects.create_user('carol', password=PASSWORD))
        for name in ('friend_accept', 'friend_decline', 'friend_remove'):
            for username in ('alice', 'bob'):
                self.assertEqual(self.act(name, username).status_code, 404)
        self.assertFalse(Friendship.objects.get().accepted)

    def test_actions_reject_get(self):
        for name in ACTIONS:
            self.assertEqual(self.client.get(reverse(name, args=['bob'])).status_code, 405)

    def test_anonymous_is_sent_to_login(self):
        self.client.logout()
        responses = [self.act(name, 'bob') for name in ACTIONS]
        responses.append(self.client.get(reverse('people')))
        for response in responses:
            self.assertEqual(response.status_code, 302)
            self.assertIn(reverse('login'), response.url)
        self.assertFalse(Friendship.objects.exists())

    def test_unknown_user_is_404(self):
        for name in ACTIONS:
            self.assertEqual(self.act(name, 'nobody').status_code, 404)

    def test_redirects_back_only_to_own_site(self):
        people = 'https://testserver' + reverse('people')
        response = self.act('friend_request', 'bob', HTTP_REFERER=people)
        self.assertEqual(response.url, people)
        response = self.act('friend_request', 'bob', HTTP_REFERER='https://example.com/')
        self.assertEqual(response.url, reverse('profile', args=['bob']))

    def test_bare_word_referer_is_not_a_view_name(self):
        response = self.act('friend_request', 'bob', HTTP_REFERER='abc')
        self.assertEqual((response.status_code, response.url), (302, 'abc'))

    def test_people_excludes_self_staff_and_inactive(self):
        User.objects.create_user('staffer', password=PASSWORD, is_staff=True)
        User.objects.create_user('gone', password=PASSWORD, is_active=False)
        response = self.client.get(reverse('people'))
        self.assertEqual([person.username for person in response.context['people']], ['bob'])
        self.assertContains(response, reverse('friend_request', args=['bob']))

    def test_people_shows_usernames(self):
        carol = User.objects.create_user('carol', password=PASSWORD)
        Friendship.objects.create(from_user=carol, to_user=self.alice)
        response = self.client.get(reverse('people'))
        self.assertContains(response, '@bob', count=1)
        self.assertContains(response, '@carol', count=2)

    def test_people_lists_incoming_requests(self):
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        response = self.client.get(reverse('people'))
        self.assertEqual(response.context['incoming'], [self.bob])
        self.assertContains(response, reverse('friend_accept', args=['bob']))
        self.assertContains(response, reverse('friend_decline', args=['bob']))

    def test_people_lists_request_from_staff(self):
        staffer = User.objects.create_user('staffer', password=PASSWORD, is_staff=True)
        Friendship.objects.create(from_user=staffer, to_user=self.alice)
        response = self.client.get(reverse('people'))
        self.assertEqual(list(response.context['incoming']), [staffer])
        self.assertContains(response, reverse('friend_accept', args=['staffer']))
        self.assertNotIn(staffer, response.context['people'])

    def test_people_hides_request_from_inactive_user(self):
        gone = User.objects.create_user('gone', password=PASSWORD, is_active=False)
        Friendship.objects.create(from_user=gone, to_user=self.alice)
        response = self.client.get(reverse('people'))
        self.assertEqual(list(response.context['incoming']), [])

    def test_inactive_user_cannot_be_requested(self):
        User.objects.filter(pk=self.bob.pk).update(is_active=False)
        self.assertEqual(self.act('friend_request', 'bob').status_code, 404)
        self.assertFalse(Friendship.objects.exists())

    def assert_profile_offers(self, *offered):
        response = self.client.get(reverse('profile', args=['bob']))
        for name in ACTIONS:
            check = self.assertContains if name in offered else self.assertNotContains
            check(response, reverse(name, args=['bob']))

    def test_profile_shows_the_action_for_the_relation(self):
        self.assert_profile_offers('friend_request')
        friendship = Friendship.objects.create(from_user=self.alice, to_user=self.bob)
        self.assert_profile_offers('friend_remove')
        friendship.accepted = True
        friendship.save()
        self.assert_profile_offers('friend_remove')
        friendship.delete()
        Friendship.objects.create(from_user=self.bob, to_user=self.alice)
        self.assert_profile_offers('friend_accept', 'friend_decline')

    def test_own_profile_has_no_friend_action(self):
        response = self.client.get(reverse('profile', args=['alice']))
        self.assertNotContains(response, '/friends/')

    def test_nav_links_to_people(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, f'href="{reverse("people")}"')
