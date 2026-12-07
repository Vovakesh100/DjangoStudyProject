from django.contrib.auth.models import User
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse

from .models import Comment, Post
from .testing import PASSWORD, SecureClient, SecureTestCase


class CommentTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.bob = User.objects.create_user('bob', password=PASSWORD)
        self.post = Post.objects.create(author=self.bob, text='From Bob')
        self.client.force_login(self.alice)
        self.create_url = reverse('comment_create', args=[self.post.pk])
        self.detail_url = reverse('post_detail', args=[self.post.pk])

    def comment(self, author, text='Nice'):
        return Comment.objects.create(post=self.post, author=author, text=text)

    def test_add_comment(self):
        response = self.client.post(self.create_url, {'text': 'Hello'})
        self.assertRedirects(response, self.detail_url, fetch_redirect_response=False)
        self.assertTrue(Comment.objects.filter(post=self.post, author=self.alice,
                                               text='Hello').exists())

    def test_blank_comment_is_rejected(self):
        response = self.client.post(self.create_url, {'text': '   '})
        self.assertContains(response, 'This field is required.')
        self.assertFalse(Comment.objects.exists())

    def test_crlf_comment_at_the_limit_is_accepted(self):
        self.client.post(self.create_url, {'text': 'x' * 498 + '\r\ny'})
        self.assertTrue(Comment.objects.filter(text='x' * 498 + '\ny').exists())

    def test_lines_are_kept(self):
        self.client.post(self.create_url, {'text': 'one\r\ntwo'})
        response = self.client.get(self.create_url.removesuffix('comments/'))
        self.assertContains(response, 'one<br>two')

    def test_delete_own(self):
        own = self.comment(self.alice)
        response = self.client.post(reverse('comment_delete', args=[own.pk]))
        self.assertRedirects(response, self.detail_url, fetch_redirect_response=False)
        self.assertFalse(Comment.objects.exists())

    def test_delete_others_is_404(self):
        theirs = self.comment(self.alice)
        carol = User.objects.create_user('carol', password=PASSWORD)
        for user in (carol, self.bob):  # bob wrote the post, not the comment
            self.client.force_login(user)
            response = self.client.post(reverse('comment_delete', args=[theirs.pk]))
            self.assertEqual(response.status_code, 404)
        self.assertTrue(Comment.objects.filter(pk=theirs.pk).exists())

    def test_actions_reject_get(self):
        own = self.comment(self.alice)
        for url in (self.create_url, reverse('comment_delete', args=[own.pk])):
            self.assertEqual(self.client.get(url).status_code, 405)

    def test_actions_require_login_and_csrf(self):
        own = self.comment(self.alice)
        urls = (self.create_url, reverse('comment_delete', args=[own.pk]))
        csrf_client = SecureClient(enforce_csrf_checks=True)
        csrf_client.force_login(self.alice)
        self.client.logout()
        for url in urls:
            self.assertEqual(csrf_client.post(url, {'text': 'x'}).status_code, 403)
            response = self.client.post(url, {'text': 'x'})
            self.assertRedirects(response, f'/accounts/login/?next={url}',
                                 fetch_redirect_response=False)
        self.assertEqual(Comment.objects.count(), 1)

    def test_text_is_escaped(self):
        self.comment(self.bob, '<script>x</script>')
        response = self.client.get(self.detail_url)
        self.assertNotContains(response, '<script>x')
        self.assertContains(response, '&lt;script&gt;x')

    def test_listed_oldest_first_with_delete_only_for_own(self):
        theirs = self.comment(self.bob, 'older')
        own = self.comment(self.alice, 'newer')
        response = self.client.get(self.detail_url)
        self.assertEqual(list(response.context['comments']), [theirs, own])
        self.assertContains(response, reverse('comment_delete', args=[own.pk]))
        self.assertNotContains(response, reverse('comment_delete', args=[theirs.pk]))

    def test_count_is_shown_wherever_a_post_is(self):
        self.client.force_login(self.bob)
        self.comment(self.alice)
        self.comment(self.bob)
        for url in (reverse('index'), reverse('profile', args=['bob']), self.detail_url):
            self.assertContains(self.client.get(url), '2 comments')

    def test_lists_do_not_query_per_post(self):
        self.client.force_login(self.bob)
        for url in (reverse('index'), reverse('profile', args=['bob'])):
            with CaptureQueriesContext(connection) as before:
                self.client.get(url)
            Post.objects.create(author=self.bob, text='another')
            with CaptureQueriesContext(connection) as after:
                self.client.get(url)
            self.assertEqual(len(after), len(before), url)
