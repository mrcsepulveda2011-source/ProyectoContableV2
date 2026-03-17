from django.urls import path
from .views import menu_reportes, libro_diario, balance

urlpatterns = [
    path("", menu_reportes, name="menu_reportes"),
    path("libro-diario/", libro_diario, name="libro_diario"),
    path("balance/", balance, name="balance"),
]