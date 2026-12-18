from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count
from django.db.models.deletion import ProtectedError
from django.forms import modelform_factory
from django.shortcuts import get_object_or_404, redirect, render
from .models import AcademicGroup, Course, Department

DIRECTORIES = {"departments":(Department,"Факультеты",["name","description"]),
               "groups":(AcademicGroup,"Группы",["name","department"]),
               "courses":(Course,"Курсы",["title","department","description"])}

def home(request):
    return render(request,"home.html")

@login_required
def profile(request):
    return render(request,"profile.html")

@login_required
def directory(request, section, action="list", pk=None):
    model, title, fields = DIRECTORIES[section]
    editable = request.user.has_perm("campus.change_"+model._meta.model_name)
    if action=="list":
        objects = model.objects.all().order_by("pk")
        return render(request,"directory.html",{"rows":objects,"title":title,"section":section,"editable":editable})
    operation = {"add":"add","edit":"change","delete":"delete"}[action]
    permission = "campus."+operation+"_"+model._meta.model_name
    @permission_required(permission, raise_exception=True)
    def edit(req):
        instance = get_object_or_404(model, pk=pk) if pk else None
        form = modelform_factory(model,fields=fields)(req.POST if req.method=="POST" else None,instance=instance)
        error = ""
        if req.method=="POST":
            if action=="delete":
                try:
                    instance.delete()
                    return redirect("/"+section+"/")
                except ProtectedError:
                    error="Сначала перенесите связанные объекты."
            elif form.is_valid():
                form.save()
                return redirect("/"+section+"/")
        return render(req,"edit.html",{"form":form,"action":action,"title":title,"instance":instance,"error":error})
    return edit(request)

@login_required
def analytics(request):
    dep=request.GET.get("department","")
    departments=Department.objects.all().order_by("name")
    courses=Course.objects.all()
    groups=AcademicGroup.objects.all()
    if dep.isdecimal():
        departments=departments.filter(pk=dep)
        courses=courses.filter(department_id=dep)
        groups=groups.filter(department_id=dep)
    charts=[
        ("Курсы по факультетам",[(d.name,d.total) for d in departments.annotate(total=Count("courses"))]),
        ("Запись на курсы",[(c.title,c.total) for c in courses.annotate(total=Count("students")).order_by("-total","pk")]),
        ("Студенты по группам",[(g.name,g.total) for g in groups.annotate(total=Count("students")).order_by("name")])]
    cards=[(title,rows,max([1]+[n for _,n in rows])) for title,rows in charts]
    return render(request,"analytics.html",{"charts":cards,"departments":Department.objects.all(),"selected":dep})

