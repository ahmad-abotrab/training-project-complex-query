from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
# Create your models here.
class Review(models.Model):
    reviewable_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    reviewable_id = models.PositiveSmallIntegerField()
    reviewable_object = GenericForeignKey('reviewable_type','reviewable_id')
    rating = models.DecimalField(max_digits=2, decimal_places=1)
    price = models.PositiveSmallIntegerField()
    quality = models.PositiveSmallIntegerField()
    website = models.PositiveSmallIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

