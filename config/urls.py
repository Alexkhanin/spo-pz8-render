from django.contrib import admin
from django.urls import include, path
from campus import views
urlpatterns=[path("admin/",admin.site.urls),path("accounts/",include("django.contrib.auth.urls")),
             path("",views.home,name="home"),path("profile/",views.profile,name="profile")]
from desk import pages, api
from rest_framework.routers import DefaultRouter
router=DefaultRouter()
router.register("tickets",api.Tickets,basename="tickets")
router.register("categories",api.Categories)
urlpatterns += [path("api/",include(router.urls)),path("workspace/",pages.workspace),
                path("resources/",pages.categories),path("overview/",pages.summary),path("healthz/",pages.healthz)]
