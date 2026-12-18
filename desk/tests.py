from unittest.mock import patch
from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from desk.models import Category, Event, Ticket

class WorkflowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alex=User.objects.create_user("test_owner")
        cls.other=User.objects.create_user("other_owner")
        cls.resource=Category.objects.create(name="Камеры",stock=1)
    def setUp(self):
        self.api=APIClient()
        self.api.force_login(self.alex)
        self.data={"title":"Камера для занятия","category":self.resource.pk}
    def create(self):
        res=self.api.post("/api/tickets/",self.data,format="json")
        self.assertEqual(res.status_code,201,res.data)
        self.url="/api/tickets/"+str(res.data["id"])+"/"
        return Ticket.objects.get(pk=res.data["id"])
    def change(self,status):
        return self.api.post(self.url+"transition/",{"status":status},format="json")
    def test_create_and_history(self):
        obj=self.create()
        self.assertEqual(obj.owner,self.alex)
        self.assertEqual(obj.events.get().action,"Создана")
    def test_validation(self):
        for fields in ({"title":"да"},{"status":"done"}):
            res=self.api.post("/api/tickets/",self.data|fields,format="json")
            self.assertEqual(res.status_code,400)
        self.assertFalse(Ticket.objects.exists())
    def test_transitions(self):
        obj=self.create()
        for state in ("progress","done"):
            self.assertEqual(self.change(state).status_code,200)
            obj.refresh_from_db()
            self.assertEqual(obj.status,state)
        self.assertEqual(obj.events.count(),3)
        self.resource.refresh_from_db()
        self.assertEqual(self.resource.stock,1)
    def test_forbidden_transition(self):
        obj=self.create()
        self.assertEqual(self.change("done").status_code,400)
        obj.refresh_from_db()
        self.assertEqual(obj.status,"new")
        self.assertEqual(obj.events.count(),1)
    def test_rights(self):
        obj=self.create()
        self.api.force_login(self.other)
        self.assertEqual(self.api.get("/api/tickets/").data,[])
        for res in (self.api.get(self.url), self.change("progress"),self.api.delete(self.url)):
            self.assertEqual(res.status_code,404)
        self.assertTrue(Ticket.objects.filter(pk=obj.pk).exists())
    def test_rollback(self):
        obj=self.create()
        with patch("desk.api.Event.objects.create",side_effect=RuntimeError("test rollback")):
            with self.assertRaises(RuntimeError):
                self.change("progress")
        obj.refresh_from_db();self.resource.refresh_from_db()
        self.assertEqual((obj.status,self.resource.stock,obj.events.count()),("new",1,1))
    def test_stock_limit_and_return(self):
        if not settings.LOANS:self.skipTest("Контроль остатка относится к выдаче оборудования")
        self.create()
        self.change("progress")
        self.resource.refresh_from_db()
        self.assertEqual(self.resource.stock,0)
        self.assertEqual(self.api.delete(self.url).status_code,400)
        second=self.create()
        self.assertEqual(self.change("progress").status_code,400)
        second.refresh_from_db()
        self.assertEqual(second.status,"new")
    def test_filter_and_delete(self):
        obj=self.create()
        c=Category.objects.create(name="Другая категория")
        self.api.post("/api/tickets/",self.data|{"category":c.pk},format="json")
        self.change("progress")
        res=self.api.get("/api/tickets/",{"status":"progress","category":self.resource.pk})
        self.assertEqual([r["id"] for r in res.data],[obj.pk])
        self.assertEqual(self.change("done").status_code,200)
        self.assertEqual(self.api.delete(self.url).status_code,204)
        self.assertFalse(Ticket.objects.filter(pk=obj.pk).exists())

