from django.contrib.auth.models import User
from django.db import models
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


class Post(models.Model):
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posts')
    text = models.TextField(max_length=2000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at', '-id')

    def __str__(self):
        return f'{self.author.username}: {self.text[:30]}'
