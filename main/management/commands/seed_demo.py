import os
from datetime import timedelta

from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from main.models import Comment, Friendship, Like, Post, Profile

# username: (display name, city, bio). Everyone and every place here is invented.
PEOPLE = {
    'demo': ('Demo Visitor', 'Larkspur Bay',
             'Trying things out. Say hello in the comments.'),
    'juniper': ('Juniper Quillfeather', 'Cedar Hollow',
                'Weekend baker, weekday spreadsheet tamer.'),
    'basil': ('Basil Thornwhistle', 'Port Amberly',
              'I repair old bicycles and rarely finish my coffee while it is hot.'),
    'marigold': ('Marigold Fennick', 'Larkspur Bay',
                 'Balcony gardener. Currently losing a negotiation with snails.'),
    'rowan': ('Rowan Pebblebrook', 'Windmere Cross',
              'Slow runner, fast reader.'),
    'clover': ('Clover Ashgrove', 'Cedar Hollow',
               'Learning watercolours one muddy sky at a time.'),
    'fennel': ('Fennel Brightwater', 'Port Amberly',
               'Board games, soup and long train rides.'),
}
FRIENDS = ('juniper', 'basil', 'marigold', 'rowan')
PENDING = 'clover'

# (author, text, likers, ((commenter, comment), ...)), oldest first.
POSTS = (
    ('fennel', 'Made a pot of leek and potato soup big enough for the whole street.',
     ('basil',), (('basil', 'I live on that street. Just saying.'),)),
    ('juniper', 'First sourdough that did not double as a doorstop. I am very proud.',
     ('demo', 'basil', 'marigold'),
     (('marigold', 'That crust! Please share the method.'),
      ('juniper', 'Mostly patience and a very warm windowsill.'))),
    ('basil', ('Rescued a green three-speed from a shed today. New chain, new cables, '
               'and it rides like it never stopped.'),
     ('demo', 'rowan'), (('rowan', 'Does it have a basket? It needs a basket.'),)),
    ('marigold', 'The tomatoes have turned red at last. All four of them.',
     ('juniper', 'demo'), (('demo', 'Four is a harvest. Congratulations!'),)),
    ('rowan', 'Ran the harbour loop without stopping. It only took me since spring.',
     ('demo', 'juniper', 'basil'), (('juniper', 'Brilliant work. Celebratory bread?'),)),
    ('demo', 'Hello everyone! Just joined. What is everybody reading this month?',
     ('rowan', 'marigold'),
     (('rowan', 'A mystery set in a lighthouse. Cannot put it down.'),
      ('marigold', 'A seed catalogue, if that counts.'))),
    ('clover', 'Painted the same hill five times. The fifth one almost looks like a hill.',
     ('marigold',), ()),
    ('basil', 'Free to a good home: one box of mismatched bicycle bells.',
     ('juniper',), (('demo', 'Do any of them still ring?'), ('basil', 'Loudly.'))),
    ('juniper', 'Cinnamon buns on Saturday morning. Bring your own mug.',
     ('demo', 'rowan', 'marigold', 'basil'), (('rowan', 'I will run there.'),)),
)


class Command(BaseCommand):
    help = 'Create synthetic demo data. Needs DJANGO_DEMO_PASSWORD; safe to run again.'

    @transaction.atomic
    def handle(self, *args, **options):
        password = os.environ.get('DJANGO_DEMO_PASSWORD')
        if not password:
            raise CommandError('Set DJANGO_DEMO_PASSWORD first.')
        try:
            validate_password(password, User(username='demo'))
        except ValidationError as error:
            raise CommandError(f'DJANGO_DEMO_PASSWORD: {" ".join(error.messages)}') from error

        users = {name: self._user(name, *details) for name, details in PEOPLE.items()}
        demo = users['demo']
        # The demo password is meant to be shared, so it must never open a privileged account.
        if demo.is_staff or demo.is_superuser:
            raise CommandError('The existing "demo" account is staff; nothing was changed.')
        demo.set_password(password)
        demo.is_active = True
        demo.save(update_fields=['password', 'is_active'])

        for name in (*FRIENDS, PENDING):
            # The pair may already exist in either direction.
            if not Friendship.between(users[name], demo).exists():
                Friendship.objects.create(from_user=users[name], to_user=demo,
                                          accepted=name in FRIENDS)

        now = timezone.now()
        for index, (author, text, likers, comments) in enumerate(POSTS):
            # Not get_or_create: demo visitors can duplicate a seeded text.
            # The oldest match is the seeded one.
            post = Post.objects.filter(author=users[author], text=text).order_by('pk').first()
            if not post:
                # Over a day apart, so no two share a date; the extra minutes vary the time of day.
                age = timedelta(days=1, minutes=97) * (len(POSTS) - index)
                post = self._create_at(now - age, Post, author=users[author], text=text)
            for name in likers:
                Like.objects.get_or_create(post=post, user=users[name])
            for hours, (name, comment) in enumerate(comments, 1):
                if not Comment.objects.filter(post=post, author=users[name], text=comment).exists():
                    self._create_at(min(post.created_at + timedelta(hours=2 * hours), now),
                                    Comment, post=post, author=users[name], text=comment)

        self.stdout.write(self.style.SUCCESS('Demo data is ready. Log in as "demo".'))

    def _create_at(self, when, model, **fields):
        obj = model.objects.create(**fields)
        # auto_now_add ignores a value given to create().
        model.objects.filter(pk=obj.pk).update(created_at=when)
        obj.created_at = when
        return obj

    def _user(self, username, display_name, city, bio):
        user, created = User.objects.get_or_create(
            username=username, defaults={'password': make_password(None)})
        if created:
            Profile.objects.filter(user=user).update(
                display_name=display_name, city=city, bio=bio)
        elif username != 'demo' and user.has_usable_password():
            raise CommandError(f'"{username}" is an existing account; nothing was changed.')
        return user
