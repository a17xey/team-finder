from urllib.parse import urlencode

from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import LoginForm, ProfileForm, RegisterForm
from .models import Skill, User


def register(request):
    if request.user.is_authenticated:
        return redirect('projects:list')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('users:login')
    return render(request, 'users/register.html', {'form': form})


def sign_in(request):
    if request.user.is_authenticated:
        return redirect('projects:list')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.user)
        return redirect('projects:list')
    return render(request, 'users/login.html', {'form': form})


@login_required
@require_POST
def sign_out(request):
    logout(request)
    return redirect('projects:list')


def user_list(request):
    users = User.objects.order_by('-date_joined', '-pk')
    skill = request.GET.get('skill', '')
    if skill:
        users = users.filter(skills__name=skill)
    page = Paginator(users, 12).get_page(request.GET.get('page'))
    return render(request, 'users/participants.html', {
        'page_obj': page,
        'all_skills': Skill.objects.order_by('name').values_list('name', flat=True),
        'active_skill': skill,
        'query_prefix': urlencode({'skill': skill}) + '&' if skill else '',
    })


def user_detail(request, pk):
    user = get_object_or_404(User, pk=pk)
    return render(request, 'users/user-details.html', {'user': user})


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('users:detail', pk=request.user.pk)
    return render(request, 'users/edit_profile.html', {'form': form})


@login_required
def change_password(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        return redirect('users:detail', pk=user.pk)
    return render(request, 'users/change_password.html', {'form': form})


@login_required
@require_POST
def add_skill(request, pk):
    from projects.views import change_skill
    if request.user.pk != pk:
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden()
    return change_skill(request, request.user.skills)


@login_required
@require_POST
def remove_skill(request, pk, skill_id):
    from django.http import HttpResponseForbidden, JsonResponse
    if request.user.pk != pk:
        return HttpResponseForbidden()
    request.user.skills.remove(get_object_or_404(Skill, pk=skill_id))
    return JsonResponse({'status': 'ok'})
