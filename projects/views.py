import json
from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from accounts.models import Skill
from .forms import ProjectForm
from .models import Project


def project_list(request):
    projects = Project.objects.select_related('owner').prefetch_related(
        'participants', 'favorited_by'
    )
    skill = request.GET.get('skill', '')
    if skill:
        projects = projects.filter(skills__name=skill)
    page = Paginator(projects, 12).get_page(request.GET.get('page'))
    return render(request, 'projects/project_list.html', {
        'projects': projects, 'page_obj': page,
        'all_skills': Skill.objects.order_by('name').values_list('name', flat=True),
        'active_skill': skill,
        'query_prefix': urlencode({'skill': skill}) + '&' if skill else '',
    })


def project_detail(request, pk):
    project = get_object_or_404(Project.objects.select_related('owner'), pk=pk)
    return render(request, 'projects/project-details.html', {'project': project})


@login_required
def project_form(request, pk=None):
    project = get_object_or_404(Project, pk=pk) if pk else None
    if project and project.owner_id != request.user.pk:
        return HttpResponseForbidden()
    form = ProjectForm(request.POST or None, instance=project)
    if request.method == 'POST' and form.is_valid():
        project = form.save(commit=False)
        project.owner = request.user
        project.save()
        return redirect('projects:detail', pk=project.pk)
    return render(request, 'projects/create-project.html', {'form': form, 'is_edit': bool(pk)})


@login_required
@require_POST
def complete(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return HttpResponseForbidden()
    project.status = Project.Status.CLOSED
    project.save(update_fields=['status'])
    return JsonResponse({'status': 'ok'})


@login_required
@require_POST
def participate(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id == request.user.pk or project.status != Project.Status.OPEN:
        return JsonResponse({'status': 'error'}, status=403)
    if project.participants.filter(pk=request.user.pk).exists():
        project.participants.remove(request.user)
        joined = False
    else:
        project.participants.add(request.user)
        joined = True
    return JsonResponse({'status': 'ok', 'participant': joined})


@login_required
@require_POST
def favorite(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.favorited_by.filter(pk=request.user.pk).exists():
        project.favorited_by.remove(request.user)
    else:
        project.favorited_by.add(request.user)
    next_url = request.POST.get('next', '')
    if url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect('projects:detail', pk=pk)


def skill_list(request):
    skills = Skill.objects.filter(
        name__icontains=request.GET.get('q', '')[:80]
    ).order_by('name')[:20]
    return JsonResponse(list(skills.values('id', 'name')), safe=False)


def change_skill(request, relation):
    try:
        data = json.loads(request.body)
        if data.get('skill_id'):
            skill = get_object_or_404(Skill, pk=data['skill_id'])
        else:
            name = data.get('name', '').strip()
            if not name or len(name) > 80:
                return JsonResponse({'error': 'Неверное название'}, status=400)
            skill, _ = Skill.objects.get_or_create(name=name)
    except (ValueError, TypeError):
        return JsonResponse({'error': 'Неверные данные'}, status=400)
    relation.add(skill)
    return JsonResponse({'id': skill.pk, 'name': skill.name})


@login_required
@require_POST
def add_skill(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return HttpResponseForbidden()
    return change_skill(request, project.skills)


@login_required
@require_POST
def remove_skill(request, pk, skill_id):
    project = get_object_or_404(Project, pk=pk)
    if project.owner_id != request.user.pk:
        return HttpResponseForbidden()
    project.skills.remove(get_object_or_404(Skill, pk=skill_id))
    return JsonResponse({'status': 'ok'})
