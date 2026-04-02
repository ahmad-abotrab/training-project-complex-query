from django.contrib import admin
from .models import (
    Product, ProductTranslation,
    Stock, StockExtra,
    Extra, ExtraTranslation,
    ExtraValue, ExtraValueTranslation,
    Brand, Category,
    Country, ProductCountry,
    ProductGallery,
    Unit, UnitTranslation)

myModels = [Product, ProductTranslation,
            Stock, StockExtra,
            Extra, ExtraTranslation,
            ExtraValue, ExtraValueTranslation,
            Brand, Category,
            Country, ProductCountry,
            ProductGallery,
            Unit, UnitTranslation]

admin.site.register(myModels)