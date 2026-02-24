# sotuv/services.py
from django.utils import timezone
from .models import Sotuv, SotuvQatori
from kirim.models import Partiya


def dori_sotish(dori, sotish_miqdori):
    """
    FIFO: yaroqlilik muddati eng yaqin partiyadan birinchi sotadi
    """
    # Faqat muddati o'tmagan va qoldig'i bor partiyalar
    partiyalar = Partiya.objects.filter(
        dori=dori,
        qoldiq__gt=0,
        yaroqlilik_muddati__gt=timezone.now().date()
    ).order_by('yaroqlilik_muddati')  # FIFO — eng yaqin muddat birinchi

    # Yetarli qoldiq bormi?
    mavjud = sum(p.qoldiq for p in partiyalar)
    if mavjud < sotish_miqdori:
        raise ValueError(
            f"Yetarli qoldiq yo'q. Mavjud: {mavjud} {dori.get_birlik_display()}"
        )

    sotuv = Sotuv.objects.create()
    qolgan = sotish_miqdori

    for partiya in partiyalar:
        if qolgan <= 0:
            break

        olinadi = min(partiya.qoldiq, qolgan)

        SotuvQatori.objects.create(
            sotuv=sotuv,
            partiya=partiya,
            miqdor=olinadi,
            narx=partiya.sotish_narxi
        )

        partiya.qoldiq -= olinadi
        partiya.save()

        qolgan -= olinadi

    return sotuv