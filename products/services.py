from django.contrib.contenttypes.models import ContentType
from django.core.exceptions import FieldDoesNotExist
from django.db.models import Count
from django.db.models.aggregates import Avg, Sum
from django.db.models.query import QuerySet
from django.db.models.query_utils import Q

from .models import Product, ProductStatus, ProductTranslation
from shops.models import ShopStatus

def product_filter(filters: dict, lang: str = "Eng") -> QuerySet :
    """
    :param filters:
    :param lang:
    """
    # 1. Hard filters (always applied)
    product_ct = ContentType.objects.get_for_model(Product)
    published_products_filter = Q(status = ProductStatus.PUBLISHED)
    active_products_filter = Q(active = True)
    products = (Product.objects.prefetch_related()
                .filter(published_products_filter & active_products_filter)
                .annotate(reviews_count=Count('reviews', filter=Q(reviews__reviewable_type=product_ct)),
                          reviews_avg_rating=Avg('reviews__rating',filter=Q(reviews__reviewable_type=product_ct)),
                          reviews_sum_price=Sum('reviews__price',filter=Q(reviews__reviewable_type=product_ct)),
                          reviews_sum_website=Sum('reviews__website',filter=Q(reviews__reviewable_type=product_ct)),
                          ))

    # 2. Existence filters
    locale_translation_filter = Q(translations__locale=lang)
    active_category_filter = Q(category__active=True)
    approved_shop_filter = Q(shop__status=ShopStatus.APPROVED)

    quantity_stock_filter = Q(stocks__quantity__gt=0) if not filters.get('withstockzero',False) else Q(stocks__quantity__gte=0)
    price_stock_filter = Q(stocks__price__gt=0)
    available_stock_filter = quantity_stock_filter & price_stock_filter
    products = products.filter(locale_translation_filter &
                               active_category_filter &
                               approved_shop_filter &
                               available_stock_filter)

    # 3. Dynamic filters from filters dict
    filters_map = {
        'country_id' : Q(countries__pk = filters.get('country_id')),
        'category_id': Q(category__pk=filters.get('category_id')),
        'brand_id': Q(brand__pk=filters.get('brand_id')),
        'shop_id': Q(shop__pk=filters.get('shop_id')),
        'range': Q(min_price__gte=filters.get('range', [0, 100])[0]) & Q(max_price__lte=filters.get('range', [0, 100])[1]),
        'withstockzero' : quantity_stock_filter,
        'search' : locale_translation_filter & Q(translations__title__icontains=filters.get('search', None))
    }

    dynamic_query = Q()

    for key, value in filters.items():
        if key in filters_map and value not in [None, '', []]:
            dynamic_query &= filters_map[key]

    products = products.filter(dynamic_query)
    column = filters.get('column', None)
    sort = filters.get('sort', "asc")
    if has_field(products,column):
        products = products.order_by(column) if sort == "asc" else products.order_by(f"-{column}")

    return products


def has_field(queryset, field_name):
    model = queryset.model  # Get the model class from the QuerySet
    try:
        model._meta.get_field(field_name)
        return True
    except FieldDoesNotExist:
        return False