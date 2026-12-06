from django.contrib import admin

from .models import Comment, Friendship, Post, Profile

admin.site.register(Profile)
admin.site.register(Post)
admin.site.register(Friendship)
admin.site.register(Comment)
