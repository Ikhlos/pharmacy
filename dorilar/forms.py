# dorilar/forms.py
from django import forms
from .models import Dori, Kategoriya


class DoriForm(forms.ModelForm):
    class Meta:
        model = Dori
        fields = ['nomi', 'kategoriya', 'birlik', 'minimum_qoldiq']
        widgets = {
            'nomi': forms.TextInput(attrs={'placeholder': 'Dori nomi'}),
            'minimum_qoldiq': forms.NumberInput(attrs={'min': 0}),
        }


class KategoriyaForm(forms.ModelForm):
    class Meta:
        model = Kategoriya
        fields = ['nomi']