from django.contrib.auth.models import User
from django.urls import reverse

from .models import Post
from .testing import PASSWORD, SecureClient, SecureTestCase


class PostTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.bob = User.objects.create_user('bob', password=PASSWORD)
        self.post = Post.objects.create(author=self.bob, text='From Bob')
        self.client.force_login(self.alice)

    def test_create(self):
        self.client.post(reverse('post_create'), {'text': 'Hi'})
        self.assertTrue(Post.objects.filter(author=self.alice, text='Hi').exists())

    def test_blank_text_is_rejected(self):
        self.client.post(reverse('post_create'), {'text': '   '})
        self.assertEqual(Post.objects.count(), 1)

    def test_too_long_text_is_rejected(self):
        response = self.client.post(reverse('post_create'), {'text': 'x' * 2001})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Post.objects.count(), 1)

    def test_crlf_text_at_the_limit_is_accepted(self):
        self.client.post(reverse('post_create'), {'text': 'x' * 1998 + '\r\ny'})
        self.assertTrue(Post.objects.filter(text='x' * 1998 + '\ny').exists())

    def test_publish_returns_to_the_sending_page(self):
        feed = 'https://testserver' + reverse('index')
        own_profile = reverse('profile', args=['alice'])
        new_post = 'https://testserver' + reverse('post_create')
        # The last two: another site, and a resend from the error page of post_create itself.
        for referer, target in ((feed, feed), ('https://example.com/', own_profile),
                                (new_post, own_profile)):
            with self.subTest(referer=referer):
                response = self.client.post(reverse('post_create'), {'text': 'Hi'},
                                            HTTP_REFERER=referer)
                self.assertEqual(response.url, target)

    def test_author_can_edit_and_delete(self):
        own = Post.objects.create(author=self.alice, text='a')
        self.client.post(reverse('post_edit', args=[own.pk]), {'text': 'b'})
        own.refresh_from_db()
        self.assertEqual(own.text, 'b')
        self.client.post(reverse('post_delete', args=[own.pk]))
        self.assertFalse(Post.objects.filter(pk=own.pk).exists())

    def test_others_cannot_edit_or_delete(self):
        for name in ('post_edit', 'post_delete'):
            response = self.client.post(reverse(name, args=[self.post.pk]), {'text': 'x'})
            self.assertEqual(response.status_code, 404)
        self.assertEqual(Post.objects.get(pk=self.post.pk).text, self.post.text)

    def test_delete_rejects_get(self):
        own = Post.objects.create(author=self.alice, text='a')
        self.assertEqual(self.client.get(reverse('post_delete', args=[own.pk])).status_code, 405)

    def test_text_is_escaped(self):
        post = Post.objects.create(author=self.bob, text='<script>x</script>')
        response = self.client.get(reverse('post_detail', args=[post.pk]))
        self.assertNotContains(response, '<script>x')
        self.assertContains(response, '&lt;script&gt;x')

    def test_post_without_csrf_token_is_rejected(self):
        client = SecureClient(enforce_csrf_checks=True)
        client.force_login(self.alice)
        own = Post.objects.create(author=self.alice, text='a')
        for url in (reverse('post_create'), reverse('post_edit', args=[own.pk]),
                    reverse('post_delete', args=[own.pk])):
            with self.subTest(url=url):
                self.assertEqual(client.post(url, {'text': 'x'}).status_code, 403)
        self.assertEqual(list(self.alice.posts.values_list('text', flat=True)), ['a'])

    def test_pages_require_login(self):
        self.client.logout()
        for url in (reverse('post_create'), reverse('post_detail', args=[self.post.pk]),
                    reverse('post_edit', args=[self.post.pk]),
                    reverse('post_delete', args=[self.post.pk])):
            self.assertEqual(self.client.post(url, {'text': 'x'}).status_code, 302)
        self.assertEqual(list(Post.objects.values_list('text', flat=True)), ['From Bob'])

    def test_profile_lists_only_that_users_posts_newest_first(self):
        Post.objects.create(author=self.bob, text='Later from Bob')
        Post.objects.create(author=self.alice, text='From Alice')
        response = self.client.get(reverse('profile', args=['bob']))
        body = response.content.decode()
        self.assertLess(body.index('Later from Bob'), body.index('From Bob'))
        self.assertNotContains(response, 'From Alice')
        self.assertNotContains(response, f'action="{reverse("post_create")}"')
        self.assertNotContains(response, reverse('post_delete', args=[self.post.pk]))

    def test_own_profile_has_new_post_form_and_post_actions(self):
        own = Post.objects.create(author=self.alice, text='a')
        response = self.client.get(reverse('profile', args=['alice']))
        self.assertContains(response, f'action="{reverse("post_create")}"')
        self.assertContains(response, f'href="{reverse("post_edit", args=[own.pk])}"')
        self.assertContains(response, f'action="{reverse("post_delete", args=[own.pk])}"')

    def test_delete_is_behind_a_confirmation(self):
        own = Post.objects.create(author=self.alice, text='a')
        response = self.client.get(reverse('post_detail', args=[own.pk]))
        self.assertContains(response, '<summary>Delete post</summary>')
        self.assertContains(response, 'Yes, delete</button>')

    def test_post_and_comment_boxes_have_their_own_labels(self):
        response = self.client.get(reverse('post_detail', args=[self.post.pk]))
        self.assertContains(response, '>Comment:</label>')
        self.assertContains(response, '<textarea name="text"')
        self.assertContains(self.client.get(reverse('index')), '>Post text:</label>')
