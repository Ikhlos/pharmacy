# kirim/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.forms import formset_factory
from .models import Kirim, Partiya
from .forms import KirimForm, PartiyaForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator


@login_required
def kirim_royxat(request):
    kirimlar = Kirim.objects.prefetch_related('partiyalar__dori').all()

    paginator = Paginator(kirimlar, 20)
    page = request.GET.get('page', 1)
    kirimlar_page = paginator.get_page(page)

    if request.htmx:
        return render(request, 'kirim/partials/jadval.html', {
            'kirimlar': kirimlar_page,
            'page_obj': kirimlar_page,
        })

    return render(request, 'kirim/royxat.html', {
        'kirimlar': kirimlar_page,
        'page_obj': kirimlar_page,
    })


@login_required
def kirim_qoshish(request):
    PartiyaFormSet = formset_factory(PartiyaForm, extra=1, can_delete=True)

    if request.method == 'POST':
        kirim_form = KirimForm(request.POST)
        formset = PartiyaFormSet(request.POST, prefix='partiya')

        if kirim_form.is_valid() and formset.is_valid():
            kirim = kirim_form.save()

            for form in formset:
                if form.cleaned_data and not form.cleaned_data.get('DELETE'):
                    partiya = form.save(commit=False)
                    partiya.kirim = kirim
                    partiya.qoldiq = partiya.miqdor
                    partiya.save()

            messages.success(request, f'Kirim #{kirim.pk} saqlandi!')
            return redirect('kirim:royxat')
    else:
        kirim_form = KirimForm()
        formset = PartiyaFormSet(prefix='partiya')

    return render(request, 'kirim/forma.html', {
        'kirim_form': kirim_form,
        'formset': formset,
    })


@login_required
def kirim_detail(request, pk):
    kirim = get_object_or_404(Kirim, pk=pk)
    return render(request, 'kirim/detail.html', {'kirim': kirim})