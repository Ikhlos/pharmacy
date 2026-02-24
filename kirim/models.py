from django.db import models
from django.utils import timezone


class Kirim(models.Model):
    sana = models.DateField(default=timezone.now)
    yetkazuvchi = models.CharField(max_length=200, blank=True)
    izoh = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Kirim'
        verbose_name_plural = 'Kirimlar'
        ordering = ['-sana']

    def __str__(self):
        return f"Kirim #{self.pk} — {self.sana}"

    def umumiy_summa(self):
        return sum(p.kirim_summasi() for p in self.partiyalar.all())


class Partiya(models.Model):
    kirim = models.ForeignKey(
        Kirim, on_delete=models.CASCADE,
        related_name='partiyalar'
    )
    dori = models.ForeignKey(
        'dorilar.Dori', on_delete=models.CASCADE,
        related_name='partiyalar'
    )
    miqdor = models.IntegerField()
    qoldiq = models.IntegerField()
    kirim_narxi = models.DecimalField(max_digits=10, decimal_places=2)
    sotish_narxi = models.DecimalField(max_digits=10, decimal_places=2)
    yaroqlilik_muddati = models.DateField()

    class Meta:
        verbose_name = 'Partiya'
        verbose_name_plural = 'Partiyalar'
        ordering = ['yaroqlilik_muddati']  # FIFO uchun

    def __str__(self):
        return f"{self.dori.nomi} | muddat: {self.yaroqlilik_muddati}"

    def kirim_summasi(self):
        return self.miqdor * self.kirim_narxi

    def tugayaptimi(self, kunlar=30):
        from datetime import date, timedelta
        return self.yaroqlilik_muddati <= date.today() + timedelta(days=kunlar)