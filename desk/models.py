from django.conf import settings
from django.db import models

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    stock = models.PositiveIntegerField(default=3)
    def __str__(self):
        return self.name

class Ticket(models.Model):
    category = models.ForeignKey(Category,on_delete=models.PROTECT,related_name="tickets")
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE)
    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=12,choices=[("new","Новая"),("progress","В работе"),("done","Завершена")],default="new")
    created_at = models.DateTimeField(auto_now_add=True)

class Event(models.Model):
    ticket = models.ForeignKey(Ticket,on_delete=models.CASCADE,related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT)
    action = models.CharField(max_length=100)
    occurred_at = models.DateTimeField(auto_now_add=True)

