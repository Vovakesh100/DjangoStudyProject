from typing import ClassVar

from django import forms

from .models import Comment, Post, Profile


class LFCharField(forms.CharField):
    """Browsers send CRLF, but `maxlength` counts a line break as one character."""

    def to_python(self, value):
        return super().to_python(value).replace('\r\n', '\n')


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ('display_name', 'bio', 'city')
        field_classes: ClassVar = {'bio': LFCharField}


class NextForm(forms.Form):
    next = forms.CharField(required=False)


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields = ('text',)
        field_classes: ClassVar = {'text': LFCharField}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        field_classes: ClassVar = {'text': LFCharField}
