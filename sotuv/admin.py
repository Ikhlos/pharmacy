# sotuv/admin.py
from django.contrib import admin
from .models import Sotuv, SotuvQatori

class SotuvQatoriInline(admin.TabularInline):
    model = SotuvQatori
    extra = 0

@admin.register(Sotuv)
class SotuvAdmin(admin.ModelAdmin):
    list_display = ['pk', 'sana', 'umumiy_summa']
    inlines = [SotuvQatoriInline]