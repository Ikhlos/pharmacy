# kirim/admin.py
from django.contrib import admin
from .models import Kirim, Partiya

class PartiyaInline(admin.TabularInline):
    model = Partiya
    extra = 1

@admin.register(Kirim)
class KirimAdmin(admin.ModelAdmin):
    list_display = ['pk', 'sana', 'yetkazuvchi', 'umumiy_summa']
    inlines = [PartiyaInline]

@admin.register(Partiya)
class PartiyaAdmin(admin.ModelAdmin):
    list_display = ['dori', 'miqdor', 'qoldiq', 'kirim_narxi', 'sotish_narxi', 'yaroqlilik_muddati']
    list_filter = ['dori', 'yaroqlilik_muddati']