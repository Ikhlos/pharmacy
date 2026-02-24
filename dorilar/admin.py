# dorilar/admin.py
from django.contrib import admin
from .models import Kategoriya, Dori

@admin.register(Kategoriya)
class KategoriyaAdmin(admin.ModelAdmin):
    list_display = ['nomi']

@admin.register(Dori)
class DoriAdmin(admin.ModelAdmin):
    list_display = ['nomi', 'kategoriya', 'birlik', 'minimum_qoldiq', 'umumiy_qoldiq']
    list_filter = ['kategoriya', 'birlik']
    search_fields = ['nomi']