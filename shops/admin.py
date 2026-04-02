from django.contrib import admin

# Register your models here.
from .models import Shop, ShopTranslation
admin.site.register([Shop, ShopTranslation])