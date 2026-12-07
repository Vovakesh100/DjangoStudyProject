from django.contrib.auth.models import User
from django.urls import reverse

from .models import Comment, Friendship, Like, Post, friend_ids
from .testing import PASSWORD, SecureTestCase


class DeactivatedUserTests(SecureTestCase):
    def setUp(self):
        self.alice = User.objects.create_user('alice', password=PASSWORD)
        self.gone = User.objects.create_user('gone', password=PASSWORD, is_active=False)
        self.post = Post.objects.create(author=self.gone, text='Hidden words')
        self.client.force_login(self.alice)

    def test_friend_ids_leaves_out_inactive_users_in_both_directions(self):
        other = User.objects.create_user('other', password=PASSWORD, is_active=False)
        Friendship.objects.create(from_user=self.gone, to_user=self.alice, accepted=True)
        Friendship.objects.create(from_user=self.alice, to_user=other, accepted=True)
        self.assertEqual(friend_ids(self.alice), set())

    def test_profile_is_404(self):
        response = self.client.get(reverse('profile', args=['gone']))
        self.assertEqual(response.status_code, 404)

    def test_post_page_is_404_and_post_is_not_in_the_feed(self):
        Friendship.objects.create(from_user=self.gone, to_user=self.alice, accepted=True)
        response = self.client.get(reverse('post_detail', args=[self.post.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertNotContains(self.client.get(reverse('index')), 'Hidden words')

    def test_hidden_post_cannot_be_commented_or_liked(self):
        Like.objects.create(post=self.post, user=self.alice)
        for name in ('comment_create', 'post_like', 'post_unlike'):
            with self.subTest(name):
                response = self.client.post(reverse(name, args=[self.post.pk]), {'text': 'Hi'})
                self.assertEqual(response.status_code, 404)
        self.assertFalse(Comment.objects.exists())
        self.assertEqual(Like.objects.count(), 1)

    def test_their_comments_stay(self):
        own = Post.objects.create(author=self.alice, text='Mine')
        Comment.objects.create(post=own, author=self.gone, text='Old remark')
        response = self.client.get(reverse('post_detail', args=[own.pk]))
        self.assertContains(response, 'Old remark')

    def test_their_request_cannot_be_accepted(self):
        Friendship.objects.create(from_user=self.gone, to_user=self.alice)
        response = self.client.post(reverse('friend_accept', args=['gone']))
        self.assertEqual(response.status_code, 404)
        self.assertFalse(Friendship.objects.get().accepted)

    def test_staff_profile_and_posts_stay_visible(self):
        staffer = User.objects.create_user('staffer', password=PASSWORD, is_staff=True)
        post = Post.objects.create(author=staffer, text='Notice')
        for url in (reverse('profile', args=['staffer']),
                    reverse('post_detail', args=[post.pk])):
            self.assertContains(self.client.get(url), 'Notice')
