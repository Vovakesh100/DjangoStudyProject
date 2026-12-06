from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_POST, require_safe

from .forms import PostForm, ProfileForm
from .models import Post, Profile


# Create your views here.
def index(request):
    return render(request, 'main/index.html')
# return HttpResponse("Hello, world. You're at the polls index.")


def new(request):
    return render(request, 'main/new.html')

# return HttpResponse("hi. You're at the polls index.")


@sensitive_post_parameters()
def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.save())
        return redirect('index')
    return render(request, 'main/register.html', {'form': form})


@login_required
@require_safe
def profile(request, username):
    shown = get_object_or_404(Profile.objects.select_related('user'), user__username=username)
    posts = shown.user.posts.select_related('author__profile')
    return render(request, 'main/profile.html',
                  {'profile': shown, 'posts': posts, 'form': PostForm()})


@login_required
def profile_edit(request):
    form = ProfileForm(request.POST or None, instance=request.user.profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('profile', request.user.username)
    return render(request, 'main/profile_edit.html', {'form': form})


@login_required
def post_create(request):
    form = PostForm(request.POST or None, instance=Post(author=request.user))
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('profile', request.user.username)
    return render(request, 'main/post_form.html', {'form': form, 'heading': 'New post'})


@login_required
@require_safe
def post_detail(request, pk):
    post = get_object_or_404(Post.objects.select_related('author__profile'), pk=pk)
    return render(request, 'main/post_detail.html', {'post': post})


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
