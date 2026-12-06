from django.contrib.auth.models import User
from django.db import IntegrityError, connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .models import Comment, Like, Post
from .testing import PASSWORD, SecureClient, SecureTestCase


class LikeTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.bob = User.objects.create_user('bob', password=PASSWORD)
        self.post = Post.objects.create(author=self.bob, text='From Bob')
        self.client.force_login(self.alice)
        self.like_url = reverse('post_like', args=[self.post.pk])
        self.unlike_url = reverse('post_unlike', args=[self.post.pk])
        self.detail_url = reverse('post_detail', args=[self.post.pk])

    def test_like_twice_counts_once(self):
        for _ in range(2):
            response = self.client.post(self.like_url)
            self.assertRedirects(response, self.detail_url, fetch_redirect_response=False)
        self.assertEqual(Like.objects.filter(post=self.post, user=self.alice).count(), 1)

    def test_unlike(self):
        Like.objects.create(post=self.post, user=self.alice)
        Like.objects.create(post=self.post, user=self.bob)
        for _ in range(2):  # the second one has nothing to remove
            response = self.client.post(self.unlike_url)
            self.assertRedirects(response, self.detail_url, fetch_redirect_response=False)
        self.assertEqual([like.user for like in Like.objects.all()], [self.bob])

    def test_database_blocks_duplicate(self):
        Like.objects.create(post=self.post, user=self.alice)
        with self.assertRaises(IntegrityError):
            Like.objects.create(post=self.post, user=self.alice)

    def test_actions_reject_get(self):
        for url in (self.like_url, self.unlike_url):
            self.assertEqual(self.client.get(url).status_code, 405)
        self.assertFalse(Like.objects.exists())

    def test_actions_require_login_and_csrf(self):
        Like.objects.create(post=self.post, user=self.bob)
        csrf_client = SecureClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.alice)
        self.client.logout()
        for url in (self.like_url, self.unlike_url):
            self.assertEqual(csrf_client.post(url).status_code, 403)
            self.assertRedirects(self.client.post(url), f'/accounts/login/?next={url}',
                                 fetch_redirect_response=False)
        self.assertEqual(Like.objects.count(), 1)

    def test_missing_post_is_404(self):
        for name in ('post_like', 'post_unlike'):
            response = self.client.post(reverse(name, args=[self.post.pk + 1]))
            self.assertEqual(response.status_code, 404)

    def test_local_next_is_followed(self):
        for url in (self.like_url, self.unlike_url):
            response = self.client.post(url, {'next': '/users/bob/'})
            self.assertRedirects(response, '/users/bob/', fetch_redirect_response=False)

    def test_bare_word_next_is_not_a_view_name(self):
        for url in (self.like_url, self.unlike_url):
            for target in ('abc', 'logout'):
                response = self.client.post(url, {'next': target})
                self.assertEqual((response.status_code, response.url), (302, target))

    def test_external_next_is_ignored(self):
        response = self.client.post(reverse('post_like', args=[self.post.pk]),
                                    {'next': 'https://evil.example/'})
        self.assertRedirects(response, reverse('post_detail', args=[self.post.pk]),
                             fetch_redirect_response=False)

    def test_count_is_shown(self):
        self.client.force_login(self.bob)
        Like.objects.create(post=self.post, user=self.alice)
        for url in (reverse('index'), reverse('profile', args=['bob']), self.detail_url):
            response = self.client.get(url)
            self.assertContains(response, '1 like<')
            self.assertContains(response, f'name="next" value="{url}"')

    def test_counts_do_not_multiply(self):
        carol = User.objects.create_user('carol', password=PASSWORD)
        for user in (self.alice, carol):
            Like.objects.create(post=self.post, user=user)
        for text in ('a', 'b', 'c'):
            Comment.objects.create(post=self.post, author=self.bob, text=text)
        response = self.client.get(self.detail_url)
        self.assertContains(response, '2 likes')
        self.assertContains(response, '3 comments')

    def test_button_follows_own_like_only(self):
        Like.objects.create(post=self.post, user=self.bob)
        response = self.client.get(self.detail_url)
        self.assertContains(response, self.like_url)
        self.assertNotContains(response, self.unlike_url)
        Like.objects.create(post=self.post, user=self.alice)
        response = self.client.get(self.detail_url)
        self.assertContains(response, self.unlike_url)
        self.assertNotContains(response, self.like_url)

    def test_rejected_comment_page_does_not_send_a_post_only_url_as_next(self):
        response = self.client.post(reverse('comment_create', args=[self.post.pk]), {'text': ''})
        self.assertContains(response, 'name="next" value=""')

    def test_feed_does_not_query_per_liked_post(self):
        self.client.force_login(self.bob)
        with CaptureQueriesContext(connection) as before:
            self.client.get(reverse('index'))
        for text in ('a', 'b', 'c'):
            post = Post.objects.create(author=self.bob, text=text)
            for user in (self.alice, self.bob):
                Like.objects.create(post=post, user=user)
                Comment.objects.create(post=post, author=user, text=text)
        with CaptureQueriesContext(connection) as after:
            response = self.client.get(reverse('index'))
        self.assertContains(response, '2 likes', count=3)
        self.assertEqual(len(after), len(before))
