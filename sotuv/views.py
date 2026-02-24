# sotuv/views.py
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from .models import Sotuv, SotuvQatori
from .services import dori_sotish
from dorilar.models import Dori
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator

@login_required
def sotuv_royxat(request):
    sotuvlar = Sotuv.objects.prefetch_related('qatorlar__partiya__dori').all()

    paginator = Paginator(sotuvlar, 20)
    page = request.GET.get('page', 1)
    sotuvlar_page = paginator.get_page(page)

    if request.htmx:
        return render(request, 'sotuv/partials/jadval.html', {
            'sotuvlar': sotuvlar_page,
            'page_obj': sotuvlar_page,
        })

    return render(request, 'sotuv/royxat.html', {
        'sotuvlar': sotuvlar_page,
        'page_obj': sotuvlar_page,
    })


@login_required
def sotuv_detail(request, pk):
    sotuv = get_object_or_404(
        Sotuv.objects.prefetch_related('qatorlar__partiya__dori'), pk=pk
    )
    return render(request, 'sotuv/detail.html', {'sotuv': sotuv})


@login_required
def pos(request):
    return render(request, 'sotuv/pos.html')


@login_required
def pos_qidirish(request):
    """HTMX — barkod yoki nom bo'yicha qidirish"""
    q = request.GET.get('q', '').strip()

    if not q:
        return render(request, 'sotuv/partials/pos_natija.html', {'natijalar': []})

    # Avval barkod bo'yicha aniq qidirish
    barkod = Dori.objects.filter(barkod=q).first()
    if barkod:
        dorilar = [barkod]
    else:
        # Nom bo'yicha qidirish
        dorilar = list(Dori.objects.filter(nomi__icontains=q)[:8])

    # Har bir dori uchun narx va qoldiq
    natijalar = []
    for dori in dorilar:
        qoldiq = dori.umumiy_qoldiq()
        # FIFO — eng yaqin muddatli partiyaning narxi
        partiya = dori.partiyalar.filter(
            qoldiq__gt=0,
            yaroqlilik_muddati__gt=timezone.now().date()
        ).order_by('yaroqlilik_muddati').first()

        natijalar.append({
            'dori': dori,
            'qoldiq': qoldiq,
            'narx': partiya.sotish_narxi if partiya else 0,
        })

    return render(request, 'sotuv/partials/pos_natija.html', {'natijalar': natijalar})


@login_required
def pos_sotuv(request):
    """Cart dan sotuv amalga oshirish"""
    if request.method != 'POST':
        return JsonResponse({'xato': 'POST kerak'}, status=405)

    try:
        data = json.loads(request.body)
        cart = data.get('cart', [])

        if not cart:
            return JsonResponse({'xato': 'Savat bo\'sh!'}, status=400)

        oxirgi_sotuv_id = None

        for item in cart:
            dori = Dori.objects.get(pk=item['dori_id'])
            sotuv = dori_sotish(dori, int(item['miqdor']))
            oxirgi_sotuv_id = sotuv.pk

        return JsonResponse({'ok': True, 'sotuv_id': oxirgi_sotuv_id})

    except Dori.DoesNotExist:
        return JsonResponse({'xato': 'Dori topilmadi!'}, status=400)
    except ValueError as e:
        return JsonResponse({'xato': str(e)}, status=400)
    except Exception as e:
        return JsonResponse({'xato': str(e)}, status=500)


@login_required
def dori_qoldiq_htmx(request):
    dori_id = request.GET.get('dori_id')
    if dori_id:
        try:
            dori = Dori.objects.get(pk=dori_id)
            qoldiq = dori.umumiy_qoldiq()
            return render(request, 'sotuv/partials/qoldiq.html', {
                'dori': dori, 'qoldiq': qoldiq
            })
        except Dori.DoesNotExist:
            pass
    return render(request, 'sotuv/partials/qoldiq.html', {'dori': None})


@login_required
def sotuv_qoshish(request):
    dorilar = Dori.objects.all()
    if request.method == 'POST':
        dori_id = request.POST.get('dori_id')
        miqdor = request.POST.get('miqdor')
        if not dori_id or not miqdor:
            messages.error(request, 'Dori va miqdorni kiriting!')
            return redirect('sotuv:qoshish')
        try:
            dori = Dori.objects.get(pk=dori_id)
            sotuv = dori_sotish(dori, int(miqdor))
            messages.success(request, f'Sotuv #{sotuv.pk} amalga oshirildi!')
            return redirect('sotuv:detail', pk=sotuv.pk)
        except ValueError as e:
            messages.error(request, str(e))
        except Dori.DoesNotExist:
            messages.error(request, 'Dori topilmadi!')
    return render(request, 'sotuv/forma.html', {'dorilar': dorilar})


@login_required
def pos_barkod(request):
    """Barkod scan — JSON javob"""
    barkod = request.GET.get('barkod', '').strip()

    try:
        dori = Dori.objects.get(barkod=barkod)
        qoldiq = dori.umumiy_qoldiq()
        partiya = dori.partiyalar.filter(
            qoldiq__gt=0,
            yaroqlilik_muddati__gt=timezone.now().date()
        ).order_by('yaroqlilik_muddati').first()

        return JsonResponse({
            'topildi': True,
            'dori_id': dori.pk,
            'nomi': dori.nomi,
            'narx': str(partiya.sotish_narxi) if partiya else '0',
            'qoldiq': qoldiq,
        })
    except Dori.DoesNotExist:
        return JsonResponse({'topildi': False})