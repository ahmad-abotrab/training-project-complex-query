from django.contrib import admin
from .models import (
    Product, ProductTranslation,
    Stock, StockExtra,
    Extra, ExtraTranslation,
    ExtraValue, ExtraValueTranslation,
    Brand, Category,
    Country, ProductCountry,
    ProductGallery)

myModels = [Product, ProductTranslation,
            Stock, StockExtra,
            Extra, ExtraTranslation,
            ExtraValue, ExtraValueTranslation,
            Brand, Category,
            Country, ProductCountry,
            ProductGallery]

admin.site.register(myModels)