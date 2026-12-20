from django.core.management.base import BaseCommand

from accounts.models import Skill, User
from projects.models import Project


class Command(BaseCommand):
    help = 'Создаёт демонстрационные профили и проекты'

    def handle(self, *args, **options):
        python, _ = Skill.objects.get_or_create(name='Python')
        design, _ = Skill.objects.get_or_create(name='Дизайн')
        people = [
            ('Анна', 'Миронова', 'anna@example.com', 'Каталог книг', python),
            ('Иван', 'Орлов', 'ivan@example.com', 'Городская карта', design),
            ('Мария', 'Лебедева', 'maria@example.com', 'Планировщик', python),
        ]
        for name, surname, email, title, skill in people:
            user, created = User.objects.get_or_create(
                email=email, defaults={'name': name, 'surname': surname}
            )
            if created:
                user.set_password('DemoPass123!')
                user.save()
            user.skills.add(skill)
            Project.objects.get_or_create(
                owner=user, name=title,
                defaults={'description': 'Учебный проект для совместной работы.'},
            )
        self.stdout.write(self.style.SUCCESS('Демонстрационные данные готовы'))
