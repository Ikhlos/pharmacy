# dorilar/urls.py
from django.urls import path
from . import views

app_name = 'dorilar'

urlpatterns = [
    path('', views.dorilar_royxat, name='royxat'),
    path('qoshish/', views.dori_qoshish, name='qoshish'),
    path('kategoriya/qoshish/', views.kategoriya_qoshish_htmx, name='kategoriya_qoshish'),
]