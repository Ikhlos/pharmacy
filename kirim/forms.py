# kirim/forms.py
from django import forms
from .models import Kirim, Partiya


class KirimForm(forms.ModelForm):
    class Meta:
        model = Kirim
        fields = ['sana', 'yetkazuvchi', 'izoh']
        widgets = {
            'sana': forms.DateInput(attrs={'type': 'date'}),
            'izoh': forms.Textarea(attrs={'rows': 2}),
        }


class PartiyaForm(forms.ModelForm):
    class Meta:
        model = Partiya
        fields = ['dori', 'miqdor', 'kirim_narxi', 'sotish_narxi', 'yaroqlilik_muddati']
        widgets = {
            'yaroqlilik_muddati': forms.DateInput(attrs={'type': 'date'}),
            'miqdor': forms.NumberInput(attrs={'min': 1}),
            'kirim_narxi': forms.NumberInput(attrs={'step': '0.01', 'min': 0}),
            'sotish_narxi': forms.NumberInput(attrs={'step': '0.01', 'min': 0}),
        }

    def save(self, commit=True):
        partiya = super().save(commit=False)
        partiya.qoldiq = partiya.miqdor  # dastlab qoldiq = miqdor
        if commit:
            partiya.save()
        return partiya