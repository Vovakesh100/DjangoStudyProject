from django.contrib.auth.models import User
from django.urls import reverse

from .models import Friendship, Post
from .testing import PASSWORD, SecureTestCase


class FeedTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.bob = User.objects.create_user('bob', password=PASSWORD)
        self.carol = User.objects.create_user('carol', password=PASSWORD)
        Friendship.objects.create(from_user=self.bob, to_user=self.alice, accepted=True)
        self.client.force_login(self.alice)

    def test_shows_own_and_friends_newest_first(self):
        first = Post.objects.create(author=self.alice, text='first')
        second = Post.objects.create(author=self.bob, text='second')
        Post.objects.create(author=self.carol, text='hidden')
        response = self.client.get(reverse('index'))
        self.assertEqual(list(response.context['page_obj']), [second, first])

    def test_pending_request_does_not_open_feed(self):
        Friendship.objects.create(from_user=self.carol, to_user=self.alice)
        Post.objects.create(author=self.carol, text='Pending from Carol')
        self.assertNotContains(self.client.get(reverse('index')), 'Pending from Carol')

    def test_anonymous_is_redirected(self):
        self.client.logout()
        response = self.client.get(reverse('index'))
        self.assertRedirects(response, '/accounts/login/?next=/', fetch_redirect_response=False)

    def test_twenty_posts_per_page_with_previous_and_next_links(self):
        for number in range(21):
            Post.objects.create(author=self.alice, text=f'post {number}')
        first = self.client.get(reverse('index'))
        self.assertEqual(len(first.context['page_obj']), 20)
        self.assertContains(first, 'href="?page=2"')
        self.assertNotContains(first, 'Previous page')
        second = self.client.get(reverse('index'), {'page': 2})
        self.assertEqual([post.text for post in second.context['page_obj']], ['post 0'])
        self.assertContains(second, 'href="?page=1"')
        self.assertNotContains(second, 'Next page')

    def test_has_new_post_form(self):
        response = self.client.get(reverse('index'))
        self.assertContains(response, f'action="{reverse("post_create")}"')
        self.assertContains(response, 'name="text"')

    def test_empty_feed_links_to_people(self):
        response = self.client.get(reverse('index'))
        link = f'<a href="{reverse("people")}">Find people</a>'
        self.assertContains(response, link, html=True)
        Post.objects.create(author=self.alice, text='first')
        self.assertNotContains(self.client.get(reverse('index')), 'Find people')
