from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "kabinet"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("kirish/", views.LoginView.as_view(), name="login"),
    path("chiqish/", LogoutView.as_view(next_page="kabinet:login"), name="logout"),
    path("parol/", views.PasswordView.as_view(), name="password"),
    path("<slug:section>/", views.SectionListView.as_view(), name="list"),
    path("<slug:section>/qoshish/", views.SectionCreateView.as_view(), name="add"),
    path("<slug:section>/<int:pk>/", views.SectionUpdateView.as_view(), name="edit"),
    path("<slug:section>/<int:pk>/ochirish/", views.SectionDeleteView.as_view(), name="delete"),
]
