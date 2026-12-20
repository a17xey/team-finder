from django.test import TestCase
from django.urls import reverse

from .models import Skill, User
from projects.models import Project


class TeamFinderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email='anna@example.com', password='StrongPass123!', name='Анна', surname='Иванова'
        )
        self.other = User.objects.create_user(
            email='ivan@example.com', password='StrongPass123!', name='Иван', surname='Орлов'
        )
        self.project = Project.objects.create(name='Книги', owner=self.user)

    def test_public_pages(self):
        for url in [
            reverse('projects:list'), reverse('projects:detail', args=[self.project.pk]),
            reverse('users:list'), reverse('users:detail', args=[self.user.pk]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_register_and_login(self):
        response = self.client.post(reverse('users:register'), {
            'name': 'Пётр', 'surname': 'Ким', 'email': 'peter@example.com',
            'password': 'StrongPass123!',
        })
        self.assertRedirects(response, reverse('users:login'))
        response = self.client.post(reverse('users:login'), {
            'email': 'peter@example.com', 'password': 'StrongPass123!',
        })
        self.assertRedirects(response, reverse('projects:list'))

    def test_project_permissions(self):
        self.assertEqual(self.client.get(reverse('projects:create')).status_code, 302)
        self.client.force_login(self.other)
        response = self.client.post(reverse('projects:edit', args=[self.project.pk]), {
            'name': 'Чужой проект', 'status': 'open',
        })
        self.assertEqual(response.status_code, 403)
        self.project.refresh_from_db()
        self.assertEqual(self.project.name, 'Книги')

    def test_participation(self):
        self.client.force_login(self.other)
        url = f'/projects/{self.project.pk}/toggle-participate/'
        self.assertTrue(self.client.post(url).json()['participant'])
        self.assertFalse(self.client.post(url).json()['participant'])

    def test_favorite_project(self):
        url = reverse('projects:favorite', args=[self.project.pk])
        self.assertEqual(self.client.post(url).status_code, 302)
        self.client.force_login(self.other)
        self.client.post(url)
        self.assertTrue(self.project.favorited_by.filter(pk=self.other.pk).exists())
        self.client.post(url)
        self.assertFalse(self.project.favorited_by.filter(pk=self.other.pk).exists())

    def test_skills(self):
        import json

        self.client.force_login(self.user)
        url = f'/users/{self.user.pk}/skills/add/'
        response = self.client.post(
            url, json.dumps({'name': 'Python'}), content_type='application/json'
        )
        self.assertEqual(response.status_code, 200)
        skill = Skill.objects.get(name='Python')
        self.assertTrue(self.user.skills.filter(pk=skill.pk).exists())
        self.assertContains(self.client.get('/users/list?skill=Python'), 'Анна')
        self.client.post(f'/users/{self.user.pk}/skills/{skill.pk}/remove/')
        self.assertFalse(self.user.skills.exists())

    def test_not_found(self):
        self.assertEqual(self.client.get('/projects/999999').status_code, 404)
