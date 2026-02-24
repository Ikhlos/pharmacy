# sotuv/urls.py
from django.urls import path
from . import views

app_name = 'sotuv'

urlpatterns = [
    path('', views.sotuv_royxat, name='royxat'),
    path('qoshish/', views.sotuv_qoshish, name='qoshish'),
    path('pos/', views.pos, name='pos'),
    path('pos/qidirish/', views.pos_qidirish, name='pos_qidirish'),
    path('pos/sotuv/', views.pos_sotuv, name='pos_sotuv'),
    path('<int:pk>/', views.sotuv_detail, name='detail'),
    path('htmx/qoldiq/', views.dori_qoldiq_htmx, name='qoldiq_htmx'),
    path('pos/barkod/', views.pos_barkod, name='pos_barkod'),
]