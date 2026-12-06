from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.debug import sensitive_post_parameters
from django.views.decorators.http import require_safe

from .forms import ProfileForm
from .models import Profile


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
    return render(request, 'main/profile.html', {'profile': shown})


@login_required
def profile_edit(request):
    form = ProfileForm(request.POST or None, instance=request.user.profile)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('profile', request.user.username)
    return render(request, 'main/profile_edit.html', {'form': form})
