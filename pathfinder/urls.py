from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("nodes/", views.nodes_api, name="nodes_api"),
    path("find-path/", views.find_path_api, name="find_path_api"),
    path("compare/", views.compare_api, name="compare_api"),
]
