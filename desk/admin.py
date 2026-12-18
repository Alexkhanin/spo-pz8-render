from django.contrib import admin
from .models import Category, Ticket, Event
admin.site.register([Category, Ticket, Event])
