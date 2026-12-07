import os
from io import StringIO
from unittest import mock

from django.contrib.auth.models import User
from django.core.management import CommandError, call_command
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string

from .models import Comment, Friendship, Like, Post, friend_ids
from .testing import SecureTestCase

MODELS = (User, Post, Comment, Like, Friendship)


def seed(password):
    env = {} if password is None else {'DJANGO_DEMO_PASSWORD': password}
    with mock.patch.dict(os.environ, env):
        if password is None:
            os.environ.pop('DJANGO_DEMO_PASSWORD', None)
        call_command('seed_demo', stdout=StringIO())


def counts():
    return [model.objects.count() for model in MODELS]


class SeedDemoTests(SecureTestCase):
    def setUp(self):
        self.password = get_random_string(20)

    def test_creates_demo_data(self):
        seed(self.password)
        demo = User.objects.get(username='demo')
        others = User.objects.exclude(pk=demo.pk)
        self.assertGreaterEqual(others.count(), 5)
        self.assertFalse(others.filter(profile__display_name='').exists())
        self.assertTrue(all(counts()))
        self.assertTrue(friend_ids(demo))
        self.assertEqual(Friendship.objects.filter(to_user=demo, accepted=False).count(), 1)

    def test_second_run_adds_nothing(self):
        seed(self.password)
        first = counts()
        seed(self.password)
        self.assertEqual(counts(), first)

    def test_dates_are_spread_into_the_past_and_kept_on_rerun(self):
        seed(self.password)
        posts = list(Post.objects.order_by('pk').values_list('created_at', flat=True))
        self.assertEqual(len({date.date() for date in posts}), len(posts))
        self.assertEqual(posts, sorted(posts))
        for comment in Comment.objects.select_related('post'):
            self.assertGreater(comment.created_at, comment.post.created_at)
            self.assertLess(comment.created_at, timezone.now())
        comments = list(Comment.objects.values_list('created_at', flat=True))
        seed(self.password)
        self.assertEqual(list(Post.objects.order_by('pk').values_list('created_at', flat=True)),
                         posts)
        self.assertEqual(list(Comment.objects.values_list('created_at', flat=True)), comments)

    def test_second_run_keeps_an_accepted_request(self):
        seed(self.password)
        Friendship.objects.filter(accepted=False).update(accepted=True)
        seed(self.password)
        self.assertFalse(Friendship.objects.filter(accepted=False).exists())

    def test_only_demo_can_log_in_and_nobody_is_staff(self):
        seed(self.password)
        self.assertFalse(User.objects.filter(is_staff=True).exists())
        self.assertFalse(User.objects.filter(is_superuser=True).exists())
        usable = [user.username for user in User.objects.all() if user.has_usable_password()]
        self.assertEqual(usable, ['demo'])
        self.assertTrue(User.objects.get(username='demo').check_password(self.password))

    def test_rerun_reactivates_demo(self):
        seed(self.password)
        User.objects.filter(username='demo').update(is_active=False)
        seed(self.password)
        self.assertTrue(self.client.login(username='demo', password=self.password))

    def test_demo_feed_is_not_empty(self):
        seed(self.password)
        self.client.force_login(User.objects.get(username='demo'))
        response = self.client.get(reverse('index'))
        self.assertTrue(response.context['page_obj'].object_list)

    def test_missing_or_weak_password_creates_nothing(self):
        for password in (None, '', get_random_string(4)):
            with self.subTest(length=len(password or '')):
                with self.assertRaises(CommandError):
                    seed(password)
                self.assertEqual(counts(), [0] * len(MODELS))

    def test_refuses_to_take_over_a_staff_account(self):
        admin = User.objects.create_user('demo', password=self.password, is_staff=True)
        with self.assertRaises(CommandError):
            seed(get_random_string(20))
        admin.refresh_from_db()
        self.assertTrue(admin.check_password(self.password))
        self.assertEqual(counts(), [1, 0, 0, 0, 0])

    def test_rerun_survives_duplicated_seeded_text(self):
        seed(self.password)
        post = Post.objects.filter(author__username='demo').get()
        Post.objects.create(author=post.author, text=post.text)
        comment = Comment.objects.first()
        Comment.objects.create(post=comment.post, author=comment.author, text=comment.text)
        before = counts()
        seed(self.password)
        self.assertEqual(counts(), before)

    def test_refuses_to_use_a_real_account_with_an_invented_name(self):
        User.objects.create_user('juniper', password=self.password)
        with self.assertRaises(CommandError):
            seed(self.password)
        self.assertEqual(counts(), [1, 0, 0, 0, 0])
