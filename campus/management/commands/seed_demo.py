import os
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User, Group, Permission
from django.conf import settings
from django.db import transaction

class Command(BaseCommand):
    @transaction.atomic
    def handle(self,*args,**kwargs):
        password=os.getenv("DEMO_PASSWORD")
        if not settings.DEBUG:
            raise CommandError("Команда создаёт учебные аккаунты только при DJANGO_DEBUG=True.")
        for name in ("student1","methodist","admin"):
            u,new=User.objects.get_or_create(username=name)
            if new:
                u.set_password(password or "Student-Lab-20")
                u.is_superuser=u.is_staff=(name=="admin")
                u.save()
        student=User.objects.get(username="student1")
        methodist=User.objects.get(username="methodist")
        role,_=Group.objects.get_or_create(name="Методист")
        role.permissions.add(*Permission.objects.filter(content_type__app_label="campus"))
        methodist.groups.add(role)
        role,_=Group.objects.get_or_create(name="Студент")
        student.groups.add(role)

        from desk.models import Category,Ticket,Event
        labels=("Проекторы","Ноутбуки") if settings.LOANS else ("Аудитории","Техника")
        titles=("Проектор для лекции","Ноутбук для практики") if settings.LOANS else ("Настроить проектор","Заменить кабель")
        for label,title in zip(labels,titles):
            category,_=Category.objects.get_or_create(name=label)
            ticket,new=Ticket.objects.get_or_create(owner=student,title=title,category=category)
            if new:
                Event.objects.create(ticket=ticket,actor=student,action="Создана")
