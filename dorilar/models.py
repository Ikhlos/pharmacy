from django.db import models


class Kategoriya(models.Model):
    nomi = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'Kategoriya'
        verbose_name_plural = 'Kategoriyalar'

    def __str__(self):
        return self.nomi


class Dori(models.Model):
    BIRLIK_CHOICES = [
        ('dona', 'Dona'),
        ('quti', 'Quti'),
        ('ml', 'ML'),
        ('gr', 'Gramm'),
    ]

    nomi = models.CharField(max_length=200)
    kategoriya = models.ForeignKey(
        Kategoriya, on_delete=models.SET_NULL,
        null=True, blank=True
    )
    birlik = models.CharField(max_length=50, choices=BIRLIK_CHOICES, default='dona')
    minimum_qoldiq = models.IntegerField(default=10)
    barkod = models.CharField(max_length=100, unique=True, null=True, blank=True)

    class Meta:
        verbose_name = 'Dori'
        verbose_name_plural = 'Dorilar'

    def __str__(self):
        return self.nomi

    def umumiy_qoldiq(self):
        from django.db.models import Sum
        from kirim.models import Partiya
        result = Partiya.objects.filter(
            dori=self,
            qoldiq__gt=0
        ).aggregate(Sum('qoldiq'))['qoldiq__sum']
        return result or 0

    def kam_qoldiqmi(self):
        return self.umumiy_qoldiq() < self.minimum_qoldiq