from django import forms

from .models import Post, Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('display_name', 'bio', 'city')


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('text',)
