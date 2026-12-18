from django.conf import settings
from django.db import transaction
from django.db.models import F
from rest_framework import serializers, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Category, Event, Ticket

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model=Category
        fields=["id","name","stock"]

class TicketSerializer(serializers.ModelSerializer):
    category_name=serializers.CharField(source="category.name",read_only=True)
    class Meta:
        model=Ticket
        fields=["id","title","description","category","category_name","status","created_at"]
    def validate_title(self,value):
        if len(value.strip()) < 5:
            raise ValidationError("Введите не менее пяти символов.")
        return value.strip()

class Categories(viewsets.ReadOnlyModelViewSet):
    permission_classes=[IsAuthenticated]
    queryset=Category.objects.order_by("name")
    serializer_class=CategorySerializer

class Tickets(viewsets.ModelViewSet):
    serializer_class=TicketSerializer
    permission_classes=[IsAuthenticated]
    def get_queryset(self):
        rows=Ticket.objects.select_related("category").filter(owner=self.request.user)
        if self.action!="list":
            return rows
        p=self.request.query_params
        if p.get("status"):
            rows=rows.filter(status=p["status"])
        if p.get("category"):
            if not p["category"].isdecimal():
                raise ValidationError("Некорректная категория.")
            rows=rows.filter(category_id=p["category"])
        if p.get("search"):
            rows=rows.filter(title__icontains=p["search"])
        order=p.get("ordering","-created_at")
        if order not in ("title","-title","created_at","-created_at"):
            raise ValidationError("Неизвестный порядок сортировки.")
        return rows.order_by(order,"pk")

    @transaction.atomic
    def perform_create(self,serializer):
        if serializer.validated_data.get("status","new")!="new":
            raise ValidationError("Начальное состояние должно быть «Новая».")
        ticket=serializer.save(owner=self.request.user)
        Event.objects.create(ticket=ticket,actor=self.request.user,action="Создана")

    @transaction.atomic
    def perform_update(self,serializer):
        old=Ticket.objects.select_for_update().get(pk=serializer.instance.pk,owner=self.request.user)
        serializer.instance=old
        target=serializer.validated_data.get("status",old.status)
        resource=serializer.validated_data.get("category",old.category)
        if old.status!="new" and resource.pk!=old.category_id:
            raise ValidationError("После начала работы категорию менять нельзя.")
        if target!=old.status:
            if {"new":"progress","progress":"done"}.get(old.status)!=target:
                raise ValidationError("Недопустимый переход статуса.")
            if settings.LOANS:
                if target=="progress":
                    updated=Category.objects.filter(pk=resource.pk,stock__gt=0).update(stock=F("stock")-1)
                    if updated!=1:
                        raise ValidationError("Свободных экземпляров нет.")
                else:
                    Category.objects.filter(pk=resource.pk).update(stock=F("stock")+1)
        ticket=serializer.save()
        Event.objects.create(ticket=ticket,actor=self.request.user,action=ticket.get_status_display() if target!=old.status else "Редактирование")

    @transaction.atomic
    def perform_destroy(self,instance):
        current=Ticket.objects.select_for_update().get(pk=instance.pk,owner=self.request.user)
        if settings.LOANS and current.status=="progress":
            raise ValidationError("Сначала верните оборудование.")
        current.delete()

    @action(detail=True,methods=["post"])
    def transition(self,request,pk=None):
        data={"status":request.data.get("status")}
        serializer=self.get_serializer(self.get_object(),data=data,partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    @action(detail=True,methods=["get"])
    def history(self,request,pk=None):
        return Response(list(self.get_object().events.order_by("pk").values("action","occurred_at","actor__username")))

