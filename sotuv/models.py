from django.db import models
from django.utils import timezone


class Sotuv(models.Model):
    sana = models.DateField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    izoh = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Sotuv'
        verbose_name_plural = 'Sotuvlar'
        ordering = ['-sana']

    def __str__(self):
        return f"Sotuv #{self.pk} — {self.sana}"

    def umumiy_summa(self):
        return sum(q.jami_summa() for q in self.qatorlar.all())


class SotuvQatori(models.Model):
    sotuv = models.ForeignKey(
        Sotuv, on_delete=models.CASCADE,
        related_name='qatorlar'
    )
    partiya = models.ForeignKey(
        'kirim.Partiya', on_delete=models.CASCADE
    )
    miqdor = models.IntegerField()
    narx = models.DecimalField(max_digits=10, decimal_places=2)

    def jami_summa(self):
        return self.miqdor * self.narx

    def __str__(self):
        return f"{self.partiya.dori.nomi} x {self.miqdor}"