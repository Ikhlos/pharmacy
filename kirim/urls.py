# kirim/urls.py
from django.urls import path
from . import views

app_name = 'kirim'

urlpatterns = [
    path('', views.kirim_royxat, name='royxat'),
    path('qoshish/', views.kirim_qoshish, name='qoshish'),
    path('<int:pk>/', views.kirim_detail, name='detail'),
]