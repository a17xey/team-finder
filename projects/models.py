from django.conf import settings
from django.db import models

from accounts.models import Skill


class Project(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'Открыт'
        CLOSED = 'closed', 'Закрыт'

    name = models.CharField('Название', max_length=200)
    description = models.TextField('Описание', blank=True)
    github_url = models.URLField('Репозиторий', blank=True)
    status = models.CharField('Статус', max_length=10, choices=Status.choices, default=Status.OPEN)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_projects'
    )
    participants = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='joined_projects', blank=True
    )
    favorited_by = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='favorite_projects', blank=True
    )
    skills = models.ManyToManyField(Skill, related_name='projects', blank=True)
    created_at = models.DateTimeField('Дата публикации', auto_now_add=True)

    class Meta:
        ordering = ['-created_at', '-pk']

    def __str__(self):
        return self.name
