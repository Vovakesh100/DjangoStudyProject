from django.contrib.auth.models import User
from django.db import models
from django.db.models import Count, Exists, F, OuterRef, Q
from django.db.models.functions import Greatest, Least
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=50, blank=True)
    bio = models.CharField(max_length=300, blank=True)
    city = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return self.user.username

    @property
    def initials(self):
        words = (self.display_name or self.user.username).split()
        return ''.join(word[0] for word in words[:2]).upper()


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, raw, **kwargs):
    # raw means a fixture is loading, which brings its own profiles.
    if created and not raw:
        Profile.objects.create(user=instance)


class PostQuerySet(models.QuerySet):
    def visible(self):
        """Posts of deactivated users are hidden everywhere."""
        return self.filter(author__is_active=True)

    def for_display(self, viewer):
        """Everything _post.html needs, without per-post queries."""
        # Meta.ordering is dropped from grouped queries, so order explicitly.
        return (self.visible().select_related('author__profile')
                .annotate(comment_count=Count('comments', distinct=True),
                          like_count=Count('likes', distinct=True),
                          liked=Exists(Like.objects.filter(post=OuterRef('pk'), user=viewer)))
                .order_by(*self.model._meta.ordering))


class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    text = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = PostQuerySet.as_manager()

    class Meta:
        ordering = ('-created_at', '-id')

    def __str__(self):
        return f'{self.author.username}: {self.text[:30]}'


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    text = models.CharField(max_length=500)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('created_at', 'id')

    def __str__(self):
        return f'{self.author.username}: {self.text[:30]}'


class Like(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='likes')

    class Meta:
        constraints = (
            models.UniqueConstraint(fields=('post', 'user'), name='unique_like'),
        )

    def __str__(self):
        return f'{self.user.username} likes post {self.post_id}'


class Friendship(models.Model):
    from_user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='friendships_sent')
    to_user = models.ForeignKey(User, on_delete=models.CASCADE,
                                related_name='friendships_received')
    accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = (
            models.UniqueConstraint(Least('from_user', 'to_user'), Greatest('from_user', 'to_user'),
                                    name='unique_friendship_pair'),
            models.CheckConstraint(condition=~Q(from_user=F('to_user')),
                                   name='no_self_friendship'),
        )

    def __str__(self):
        return f'{self.from_user.username} -> {self.to_user.username}'

    @classmethod
    def between(cls, a, b):
        return cls.objects.filter(Q(from_user=a, to_user=b) | Q(from_user=b, to_user=a))


def friend_ids(user):
    pairs = Friendship.objects.filter(Q(from_user=user) | Q(to_user=user), accepted=True,
                                      from_user__is_active=True, to_user__is_active=True)
    return {pk for pair in pairs.values_list('from_user', 'to_user') for pk in pair} - {user.pk}
