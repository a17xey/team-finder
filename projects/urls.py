from django.urls import path

from . import views

app_name = 'projects'

urlpatterns = [
    path('list', views.project_list, name='list'),
    path('list/', views.project_list),
    path('create-project', views.project_form, name='create'),
    path('create-project/', views.project_form),
    path('skills/', views.skill_list),
    path('<int:pk>', views.project_detail, name='detail'),
    path('<int:pk>/', views.project_detail),
    path('<int:pk>/edit', views.project_form, name='edit'),
    path('<int:pk>/edit/', views.project_form),
    path('<int:pk>/complete/', views.complete),
    path('<int:pk>/toggle-participate/', views.participate),
    path('<int:pk>/favorite/', views.favorite, name='favorite'),
    path('<int:pk>/skills/add/', views.add_skill),
    path('<int:pk>/skills/<int:skill_id>/remove/', views.remove_skill),
]
