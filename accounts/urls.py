from django.urls import path

from . import views
from projects.views import skill_list

app_name = 'users'

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.sign_in, name='login'),
    path('logout/', views.sign_out, name='logout'),
    path('list', views.user_list, name='list'),
    path('list/', views.user_list),
    path('edit-profile/', views.edit_profile, name='edit'),
    path('change-password/', views.change_password, name='password'),
    path('skills/', skill_list),
    path('<int:pk>/', views.user_detail, name='detail'),
    path('<int:pk>/skills/add/', views.add_skill),
    path('<int:pk>/skills/<int:skill_id>/remove/', views.remove_skill),
]
