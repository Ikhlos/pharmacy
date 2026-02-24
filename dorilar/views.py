# dorilar/views.py
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Dori, Kategoriya
from .forms import DoriForm, KategoriyaForm
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

@login_required
def dorilar_royxat(request):
    dorilar = Dori.objects.select_related('kategoriya').all()

    q = request.GET.get('q', '')
    if q:
        dorilar = dorilar.filter(nomi__icontains=q)

    paginator = Paginator(dorilar, 20)  # sahifada 20 ta
    page = request.GET.get('page', 1)
    dorilar_page = paginator.get_page(page)

    if request.htmx:
        return render(request, 'dorilar/partials/dorilar_jadval.html', {
            'dorilar': dorilar_page,
            'page_obj': dorilar_page,
        })

    return render(request, 'dorilar/royxat.html', {
        'dorilar': dorilar_page,
        'page_obj': dorilar_page,
    })


@login_required
def dori_qoshish(request):
    if request.method == 'POST':
        form = DoriForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Dori qo'shildi!")
            return redirect('dorilar:royxat')
    else:
        form = DoriForm()

    kategoriyalar = Kategoriya.objects.all().order_by('nomi')
    return render(request, 'dorilar/forma.html', {
        'form': form,
        'sarlavha': 'Yangi dori',
        'kategoriyalar': kategoriyalar,
    })


@login_required
def kategoriya_qoshish_htmx(request):
    """HTMX — yangi kategoriya qo'shish"""
    if request.method == 'POST':
        nomi = request.POST.get('nomi', '').strip()
        if nomi:
            kategoriya, yaratildi = Kategoriya.objects.get_or_create(nomi=nomi)
            return render(request, 'dorilar/partials/kategoriya_option.html', {
                'kategoriya': kategoriya,
                'yangi': yaratildi
            })
    return render(request, 'dorilar/partials/kategoriya_option.html', {'xato': True})