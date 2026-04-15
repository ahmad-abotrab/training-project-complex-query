from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from shops.models import Shop
from reviews.models import Review
# Create your models here.
class ProductStatus(models.TextChoices):
    PUBLISHED = 'Published'
    PENDING = 'Pending'
    INACTIVE = 'Inactive'

class Product(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.SET_NULL, blank=True, null=True, related_name='products')
    category = models.ForeignKey('Category', on_delete=models.SET_NULL, blank=True, null=True, related_name='products')
    brand = models.ForeignKey('Brand', on_delete=models.SET_NULL, blank=True, null=True, related_name='products')
    unit = models.ForeignKey('Unit', on_delete=models.SET_NULL, blank=True, null=True, related_name='products')
    status = models.CharField(max_length=10, choices=ProductStatus.choices, default=ProductStatus.PENDING)
    active = models.BooleanField(default=False)
    min_price = models.DecimalField(max_digits=10, decimal_places=3)
    max_price = models.DecimalField(max_digits=10, decimal_places=3)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at  = models.DateTimeField(auto_now=True)
    reviews = GenericRelation(Review,
                              content_type_field='reviewable_type',
                              object_id_field='reviewable_id',
                              related_query_name='product')

    def __str__(self):
        return f"{self.pk}_{self.status}"

class AvailableTranslations(models.TextChoices):
    AR = "Arabic"
    ENG = "Eng"

class ProductTranslation(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='translations')
    locale = models.CharField(max_length=10, choices=AvailableTranslations.choices, default=AvailableTranslations.ENG)
    title = models.CharField(max_length=255, null=False)
    description = models.TextField(null=False)
    def __str__(self):
        return f"{self.product.pk}_{self.title}_{self.locale}"

class Stock(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='stocks')
    quantity = models.IntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    sku = models.CharField(max_length=100, null=True)
    created_at = models.DateTimeField(auto_now_add=True)


class StockExtra(models.Model):
    stock = models.ForeignKey('Stock', on_delete=models.CASCADE, related_name='stock_extras')
    extra = models.ForeignKey('Extra', on_delete=models.CASCADE, related_name='stock_extras')
    extra_value = models.ForeignKey('ExtraValue', on_delete=models.CASCADE, related_name='stock_extras')

class Extra(models.Model):

    def __str__(self):
        return f"Extra {self.pk}"

class ExtraTranslation(models.Model):
    extra = models.ForeignKey('Extra', on_delete=models.CASCADE, related_name='translations')
    locale = models.CharField(max_length=10, choices=AvailableTranslations.choices)
    title = models.CharField(max_length=255)

    class Meta:
        unique_together = ('extra','locale')

class ExtraValue(models.Model):
    extra = models.ForeignKey('Extra', on_delete=models.CASCADE, related_name='values')

class ExtraValueTranslation(models.Model):
    extra_value = models.ForeignKey('ExtraValue', on_delete=models.CASCADE, related_name='translations')
    locale = models.CharField(max_length=10, choices=AvailableTranslations.choices, default=AvailableTranslations.ENG)
    title = models.CharField(max_length=255)

    class Meta:
        unique_together = ('title','locale')

class Unit(models.Model):

    def __str__(self):
        return f"{self.pk}_Unit"

class UnitTranslation(models.Model):
    unit = models.ForeignKey('Unit', on_delete=models.CASCADE)
    locale = models.CharField(max_length=10, choices= AvailableTranslations.choices, default=AvailableTranslations.ENG)
    title = models.CharField(max_length=225)
    def __str__(self):
        return f"{self.unit.pk}_{self.title}_{self.locale}"


class Category(models.Model):
    active = models.BooleanField(default=True)
    title = models.CharField(max_length=30, null=True, blank=True)

    def __str__(self):
        return f"{self.pk}_{self.title}_{self.active}"

class Brand(models.Model):
    name = models.CharField(max_length=100)

class Country(models.Model):
    name = models.CharField(max_length=20)

class ProductCountry(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='countries')
    country = models.ForeignKey('Country', on_delete=models.CASCADE, related_name='products')

class GalleryType(models.TextChoices):
    IMAGE = "Image"
    VIDEO = "Video"
    SOUND = "Sound"

class ProductGallery(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='galleries')
    path = models.CharField(max_length=500)
    type = models.CharField(max_length=10, choices=GalleryType.choices, default=GalleryType.IMAGE)