from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Укажите email')
        user = self.model(email=self.normalize_email(email), **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        if not extra_fields['is_staff'] or not extra_fields['is_superuser']:
            raise ValueError('Неверные права администратора')
        return self.create_user(email, password, **extra_fields)


class Skill(models.Model):
    name = models.CharField('Название', max_length=80, unique=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    username = None
    email = models.EmailField('Email', unique=True)
    name = models.CharField('Имя', max_length=150)
    surname = models.CharField('Фамилия', max_length=150)
    about = models.TextField('О себе', blank=True)
    phone = models.CharField('Телефон', max_length=30, blank=True)
    github_url = models.URLField('GitHub', blank=True)
    avatar = models.ImageField('Аватар', upload_to='avatars/', blank=True)
    skills = models.ManyToManyField(Skill, blank=True, related_name='users')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['name', 'surname']
    objects = UserManager()

    def __str__(self):
        return f'{self.name} {self.surname}'
