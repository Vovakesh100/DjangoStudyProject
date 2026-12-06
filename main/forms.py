from django import forms

from .models import Comment, Post, Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('display_name', 'bio', 'city')


class NextForm(forms.Form):
    next = forms.CharField(required=False)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('text',)


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
