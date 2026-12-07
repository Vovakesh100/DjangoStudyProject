from contextlib import suppress

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Q
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_safe

from .forms import CommentForm, NextForm, PostForm, ProfileForm
from .models import Comment, Friendship, Like, Post, Profile, friend_ids


@login_required
@require_safe
def index(request):
    authors = friend_ids(request.user) | {request.user.pk}
    posts = Post.objects.filter(author__in=authors).for_display(request.user)
    page_obj = Paginator(posts, 20).get_page(request.GET.get('page'))
    return render(request, 'main/feed.html', {'page_obj': page_obj, 'form': PostForm()})


@sensitive_post_parameters()
def register(request):
    if not settings.REGISTRATION_OPEN:
        raise Http404
    if request.user.is_authenticated:
        return redirect('index')
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('index')
    return render(request, 'main/register.html', {'form': form})


@login_required
@require_safe
def profile(request, username):
    owner = get_object_or_404(User, username=username, is_active=True)
    # Not get_or_create: a GET must not write.
    shown = Profile.objects.filter(user=owner).first() or Profile(user=owner)
    posts = shown.user.posts.for_display(request.user)
    return render(request, 'main/profile.html',
                  {'profile': shown, 'posts': posts, 'form': PostForm(),
                   'relation': _relations(request.user).get(shown.user_id)})


@login_required
def profile_edit(request):
    own, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=own)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('profile', request.user.username)
    return render(request, 'main/profile_edit.html', {'form': form})


@login_required
def post_create(request):
    form = PostForm(request.POST or None, instance=Post(author=request.user))
    if request.method == 'POST' and form.is_valid():
        form.save()
        # Resent from this view's own error page: going "back" would show an empty form.
        if request.META.get('HTTP_REFERER', '').endswith(request.path):
            return redirect('profile', request.user.username)
        return _back(request, request.user.username)
    return render(request, 'main/post_form.html', {'form': form, 'heading': 'New post'})


@login_required
@require_safe
def post_detail(request, pk):
    return _render_post(request, pk, CommentForm())


def _render_post(request, pk, form):
    post = get_object_or_404(Post.objects.for_display(request.user), pk=pk)
    return render(request, 'main/post_detail.html',
                  {'post': post, 'comments': post.comments.select_related('author__profile'),
                   'form': form})


@login_required
@require_POST
def comment_create(request, pk):
    post = get_object_or_404(Post.objects.visible(), pk=pk)
    form = CommentForm(request.POST, instance=Comment(post=post, author=request.user))
    if form.is_valid():
        form.save()
        return redirect('post_detail', pk)
    return _render_post(request, pk, form)


@login_required
@require_POST
def comment_delete(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    comment.delete()
    return redirect('post_detail', comment.post_id)


def _after_like(request, pk):
    form = NextForm(request.POST)
    url = form.cleaned_data['next'] if form.is_valid() else ''
    if url_has_allowed_host_and_scheme(url, {request.get_host()}, request.is_secure()):
        return HttpResponseRedirect(url)
    return redirect('post_detail', pk)


@login_required
@require_POST
def post_like(request, pk):
    Like.objects.get_or_create(post=get_object_or_404(Post.objects.visible(), pk=pk), user=request.user)
    return _after_like(request, pk)


@login_required
@require_POST
def post_unlike(request, pk):
    Like.objects.filter(post=get_object_or_404(Post.objects.visible(), pk=pk), user=request.user).delete()
    return _after_like(request, pk)


@login_required
def post_edit(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    form = PostForm(request.POST or None, instance=post)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('post_detail', post.pk)
    return render(request, 'main/post_form.html', {'form': form, 'heading': 'Edit post'})


@login_required
@require_POST
def post_delete(request, pk):
    get_object_or_404(Post, pk=pk, author=request.user).delete()
    return redirect('profile', request.user.username)


def _relations(me):
    """Map the other user's id to 'friends', 'sent' or 'received'."""
    relations = {}
    for friendship in Friendship.objects.filter(Q(from_user=me) | Q(to_user=me)):
        sent = friendship.from_user_id == me.pk
        other_id = friendship.to_user_id if sent else friendship.from_user_id
        pending = 'sent' if sent else 'received'
        relations[other_id] = 'friends' if friendship.accepted else pending
    return relations


@login_required
@require_safe
def people(request):
    # shortcut: no pagination, add it when the list outgrows one page.
    users = list(User.objects.filter(is_active=True, is_staff=False)
                 .exclude(pk=request.user.pk).select_related('profile').order_by('username'))
    relations = _relations(request.user)
    for person in users:
        person.relation = relations.get(person.pk)
    # Not taken from the directory: staff are hidden there, but their requests need an answer.
    incoming = list(User.objects.filter(is_active=True, friendships_sent__to_user=request.user,
                                        friendships_sent__accepted=False)
                    .select_related('profile').order_by('username'))
    for person in incoming:
        person.relation = 'received'
    return render(request, 'main/people.html', {'people': users, 'incoming': incoming})


def _back(request, username):
    referer = request.META.get('HTTP_REFERER')
    if url_has_allowed_host_and_scheme(referer, {request.get_host()}, request.is_secure()):
        return HttpResponseRedirect(referer)
    return redirect('profile', username)


@login_required
@require_POST
def friend_request(request, username):
    other = get_object_or_404(User, username=username, is_active=True)
    # The database constraints refuse self and duplicate requests, also concurrent ones.
    with suppress(IntegrityError), transaction.atomic():
        Friendship.objects.create(from_user=request.user, to_user=other)
    return _back(request, username)


def _incoming_request(request, username):
    return Friendship.objects.filter(from_user__username=username, to_user=request.user,
                                     accepted=False)


@login_required
@require_POST
def friend_accept(request, username):
    pending = _incoming_request(request, username).filter(from_user__is_active=True)
    if not pending.update(accepted=True):
        raise Http404
    return _back(request, username)


@login_required
@require_POST
def friend_decline(request, username):
    if not _incoming_request(request, username).delete()[0]:
        raise Http404
    return _back(request, username)


@login_required
@require_POST
def friend_remove(request, username):
    other = get_object_or_404(User, username=username)
    removable = Q(accepted=True) | Q(from_user=request.user)
    if not Friendship.between(request.user, other).filter(removable).delete()[0]:
        raise Http404
    return _back(request, username)
