from django.core.management.base import BaseCommand
from django.conf import settings
from desk.models import Category
class Command(BaseCommand):
    def handle(self,*args,**kwargs):
        names=("Проекторы","Ноутбуки") if settings.LOANS else ("Аудитории","Техника")
        for name in names:
            Category.objects.get_or_create(name=name)
