# hisobot/urls.py
from django.urls import path
from . import views

app_name = 'hisobot'

urlpatterns = [
    path('', views.hisobot_asosiy, name='asosiy'),
    path('qoldiq/', views.qoldiq_hisobot, name='qoldiq'),
]