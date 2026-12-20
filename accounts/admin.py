from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import AdminCreationForm
from .models import Skill, User


@admin.register(User)
class AccountAdmin(UserAdmin):
    add_form = AdminCreationForm
    ordering = ['email']
    list_display = ['email', 'name', 'surname', 'is_staff']
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Профиль', {'fields': (
            'name', 'surname', 'about', 'phone', 'github_url', 'avatar', 'skills'
        )}),
        ('Права', {'fields': (
            'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'
        )}),
        ('Даты', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = ((None, {'fields': ('email', 'name', 'surname', 'password1', 'password2')}),)
    filter_horizontal = ['skills', 'groups', 'user_permissions']


admin.site.register(Skill)
