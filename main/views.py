from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render
from django.views.decorators.debug import sensitive_post_parameters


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
