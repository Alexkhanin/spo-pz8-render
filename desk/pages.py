from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from .models import Category,Ticket

@login_required
def workspace(request):
    return render(request,"desk/workspace.html",{"loans":settings.LOANS})
@login_required
def categories(request):
    return render(request,"desk/categories.html",{"categories":Category.objects.order_by("name")})
@login_required
def summary(request):
    tickets=Ticket.objects.filter(owner=request.user)
    counts=[(str(label),tickets.filter(status=key).count()) for key,label in Ticket._meta.get_field("status").choices]
    return render(request,"desk/summary.html",{"counts":counts})
def healthz(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status":"ok"})

