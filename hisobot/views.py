# hisobot/views.py
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.db.models import Sum, Count, F, ExpressionWrapper, DecimalField
from datetime import date, timedelta
from kirim.models import Kirim, Partiya
from sotuv.models import Sotuv, SotuvQatori
from dorilar.models import Dori


@login_required
def hisobot_asosiy(request):
    bugun = date.today()

    # Sana filtr
    dan = request.GET.get('dan', (bugun - timedelta(days=30)).isoformat())
    gacha = request.GET.get('gacha', bugun.isoformat())

    try:
        dan_sana = date.fromisoformat(dan)
        gacha_sana = date.fromisoformat(gacha)
    except ValueError:
        dan_sana = bugun - timedelta(days=30)
        gacha_sana = bugun

    # --- KIRIM ---
    kirimlar = Kirim.objects.filter(sana__range=[dan_sana, gacha_sana])
    kirim_summasi = sum(k.umumiy_summa() for k in kirimlar)
    kirim_soni = kirimlar.count()

    # --- SOTUV ---
    sotuvlar = Sotuv.objects.filter(sana__range=[dan_sana, gacha_sana])
    sotuv_summasi = sum(s.umumiy_summa() for s in sotuvlar)
    sotuv_soni = sotuvlar.count()

    # --- FOYDA ---
    foyda = sotuv_summasi - kirim_summasi

    # --- SKLAD QOLDIG'I ---
    qoldiq_umumiy = Partiya.objects.filter(
        qoldiq__gt=0
    ).aggregate(
        jami=Sum(ExpressionWrapper(
            F('qoldiq') * F('sotish_narxi'),
            output_field=DecimalField()
        ))
    )['jami'] or 0

    # --- YAROQLILIK MUDDATI TUGAYOTGANLAR (30 kun ichida) ---
    ogohlantirish_sana = bugun + timedelta(days=30)
    tugayotganlar = Partiya.objects.filter(
        qoldiq__gt=0,
        yaroqlilik_muddati__lte=ogohlantirish_sana,
        yaroqlilik_muddati__gte=bugun
    ).select_related('dori').order_by('yaroqlilik_muddati')

    # --- MUDDATI O'TGANLAR ---
    muddat_otganlar = Partiya.objects.filter(
        qoldiq__gt=0,
        yaroqlilik_muddati__lt=bugun
    ).select_related('dori').order_by('yaroqlilik_muddati')

    # --- ENG KO'P SOTILADIGAN DORILAR ---
    top_dorilar = SotuvQatori.objects.filter(
        sotuv__sana__range=[dan_sana, gacha_sana]
    ).values(
        'partiya__dori__nomi'
    ).annotate(
        jami_miqdor=Sum('miqdor'),
        jami_summa=Sum(ExpressionWrapper(
            F('miqdor') * F('narx'),
            output_field=DecimalField()
        ))
    ).order_by('-jami_miqdor')[:10]

    # --- KUNLIK SOTUV (grafik uchun) ---
    kunlik = []
    for i in range((gacha_sana - dan_sana).days + 1):
        kun = dan_sana + timedelta(days=i)
        kun_sotuv = Sotuv.objects.filter(sana=kun)
        summa = sum(s.umumiy_summa() for s in kun_sotuv)
        kunlik.append({
            'sana': kun.strftime('%d.%m'),
            'summa': float(summa)
        })

    context = {
        'dan': dan_sana.isoformat(),
        'gacha': gacha_sana.isoformat(),
        'kirim_summasi': kirim_summasi,
        'kirim_soni': kirim_soni,
        'sotuv_summasi': sotuv_summasi,
        'sotuv_soni': sotuv_soni,
        'foyda': foyda,
        'qoldiq_umumiy': qoldiq_umumiy,
        'tugayotganlar': tugayotganlar,
        'muddat_otganlar': muddat_otganlar,
        'top_dorilar': top_dorilar,
        'kunlik': kunlik,
    }

    if request.htmx:
        return render(request, 'hisobot/partials/kontent.html', context)

    return render(request, 'hisobot/asosiy.html', context)


@login_required
def qoldiq_hisobot(request):
    """Sana bo'yicha sklad qoldig'i"""
    sana_str = request.GET.get('sana', date.today().isoformat())

    try:
        sana = date.fromisoformat(sana_str)
    except ValueError:
        sana = date.today()

    # O'sha sanada qoldiq — FIFO bo'yicha
    partiyalar = Partiya.objects.filter(
        qoldiq__gt=0,
        yaroqlilik_muddati__gte=sana
    ).select_related('dori__kategoriya').order_by(
        'dori__kategoriya__nomi', 'dori__nomi', 'yaroqlilik_muddati'
    )

    # Dori bo'yicha guruhlash
    dorilar_qoldiq = {}
    for p in partiyalar:
        key = p.dori.pk
        if key not in dorilar_qoldiq:
            dorilar_qoldiq[key] = {
                'dori': p.dori,
                'jami_qoldiq': 0,
                'jami_summa': 0,
                'partiyalar': []
            }
        dorilar_qoldiq[key]['jami_qoldiq'] += p.qoldiq
        dorilar_qoldiq[key]['jami_summa'] += float(p.qoldiq * p.sotish_narxi)
        dorilar_qoldiq[key]['partiyalar'].append(p)

    context = {
        'sana': sana.isoformat(),
        'dorilar_qoldiq': dorilar_qoldiq.values(),
        'umumiy_summa': sum(d['jami_summa'] for d in dorilar_qoldiq.values()),
    }

    if request.htmx:
        return render(request, 'hisobot/partials/qoldiq_jadval.html', context)

    return render(request, 'hisobot/qoldiq.html', context)