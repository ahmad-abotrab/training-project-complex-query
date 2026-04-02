from django.db import models
# Create your models here.
class AvailableTranslations(models.TextChoices):
    AR = "Arabic"
    ENG = "Eng"

class ShopStatus(models.TextChoices):
    APPROVED = 'Approved'
    PENDING = 'Pending'
    BLOCKED = 'Blocked'

class Shop(models.Model):
     status = models.CharField(max_length=10, choices=ShopStatus.choices, default=ShopStatus.PENDING)
     active = models.BooleanField(default=False)

class ShopTranslation(models.Model):
    shop = models.ForeignKey('Shop', on_delete= models.CASCADE, related_name='translations')
    locale = models.CharField(max_length=10, choices=AvailableTranslations.choices, default=AvailableTranslations.ENG)
    title = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.shop.pk}_{self.locale}_{self.title}"