# Django ORM Training Task — Complex Product Filter Query

**Level:** Intermediate–Advanced  
**Topic:** Complex QuerySets, Annotations, Prefetch Related, Pagination  
**Estimated Time:** 3–5 hours

---

## Background

You're working on a multi-vendor e-commerce platform. Your job is to implement a **product listing/filter endpoint** that:
- Filters products based on multiple dynamic parameters
- Joins across several related tables
- Annotates each product with aggregated review stats
- Eagerly loads all needed relationships to avoid N+1 queries
- Returns paginated results

---

## Database Schema

Below are all tables and their relevant columns. Create Django models for each.

---

### 1. `products`

| Column         | Type         | Notes                              |
|----------------|--------------|------------------------------------|
| `id`           | Integer (PK) |                                    |
| `shop_id`      | FK → shops   |                                    |
| `category_id`  | FK → categories |                                 |
| `brand_id`     | FK → brands (nullable) |                          |
| `unit_id`      | FK → units (nullable) |                           |
| `status`       | CharField    | choices: `'published'`, `'pending'`, `'inactive'` |
| `active`       | BooleanField |                                    |
| `min_price`    | DecimalField | cached min price across stocks     |
| `max_price`    | DecimalField | cached max price across stocks     |
| `created_at`   | DateTimeField|                                    |
| `updated_at`   | DateTimeField|                                    |

---

### 2. `product_translations`

| Column       | Type           | Notes                    |
|--------------|----------------|--------------------------|
| `id`         | Integer (PK)   |                          |
| `product_id` | FK → products  |                          |
| `locale`     | CharField(10)  | e.g. `'en'`, `'ar'`     |
| `title`      | CharField(255) |                          |
| `description`| TextField      | nullable                 |

---

### 3. `stocks`

| Column          | Type              | Notes                          |
|-----------------|-------------------|--------------------------------|
| `id`            | Integer (PK)      |                                |
| `product_id`    | FK → products     |                                |
| `quantity`      | IntegerField      |                                |
| `price`         | DecimalField(10,2)|                                |
| `sku`           | CharField(100)    | nullable                       |
| `created_at`    | DateTimeField     |                                |

---

### 4. `stock_extras` (the "countable" relation on stocks)

This table stores variant attributes attached to a stock (e.g. color, size).

| Column       | Type           | Notes                        |
|--------------|----------------|------------------------------|
| `id`         | Integer (PK)   |                              |
| `stock_id`   | FK → stocks    |                              |
| `extra_id`   | FK → extras    |                              |
| `extra_value_id` | FK → extra_values |                     |

---

### 5. `extras`

| Column | Type         | Notes |
|--------|--------------|-------|
| `id`   | Integer (PK) |       |

### 6. `extra_translations`

| Column     | Type           | Notes                      |
|------------|----------------|----------------------------|
| `id`       | Integer (PK)   |                            |
| `extra_id` | FK → extras    |                            |
| `locale`   | CharField(10)  |                            |
| `title`    | CharField(255) |                            |

---

### 7. `discounts`

| Column       | Type              | Notes                                     |
|--------------|-------------------|-------------------------------------------|
| `id`         | Integer (PK)      |                                           |
| `stock_id`   | FK → stocks       |                                           |
| `price`      | DecimalField(10,2)| discounted price                          |
| `start`      | DateTimeField     | discount start                            |
| `end`        | DateTimeField     | discount end                              |
| `active`     | BooleanField      |                                           |

---

### 8. `units`

| Column | Type         | Notes |
|--------|--------------|-------|
| `id`   | Integer (PK) |       |

### 9. `unit_translations`

| Column    | Type           | Notes                      |
|-----------|----------------|----------------------------|
| `id`      | Integer (PK)   |                            |
| `unit_id` | FK → units     |                            |
| `locale`  | CharField(10)  |                            |
| `title`   | CharField(255) |                            |

---

### 10. `shops`

| Column     | Type         | Notes                                           |
|------------|--------------|-------------------------------------------------|
| `id`       | Integer (PK) |                                                 |
| `status`   | CharField    | choices: `'approved'`, `'pending'`, `'blocked'` |
| `active`   | BooleanField |                                                 |

### 11. `shop_translations`

| Column    | Type           | Notes                      |
|-----------|----------------|----------------------------|
| `id`      | Integer (PK)   |                            |
| `shop_id` | FK → shops     |                            |
| `locale`  | CharField(10)  |                            |
| `title`   | CharField(255) |                            |

---

### 12. `categories`

| Column   | Type         | Notes |
|----------|--------------|-------|
| `id`     | Integer (PK) |       |
| `active` | BooleanField |       |

---

### 13. `brands`

| Column | Type         | Notes |
|--------|--------------|-------|
| `id`   | Integer (PK) |       |
| `name` | CharField    |       |

---

### 14. `product_galleries`

| Column      | Type          | Notes                   |
|-------------|---------------|-------------------------|
| `id`        | Integer (PK)  |                         |
| `product_id`| FK → products |                         |
| `path`      | CharField(500)|                         |
| `type`      | CharField(50) | e.g. `'image'`, `'video'`|

---

### 15. `reviews`

| Column           | Type              | Notes                              |
|------------------|-------------------|------------------------------------|
| `id`             | Integer (PK)      |                                    |
| `reviewable_id`  | IntegerField      | ID of the reviewed object          |
| `reviewable_type`| CharField         | e.g. `'product'`                   |
| `rating`         | DecimalField(3,1) | 1.0 – 5.0                          |
| `price`          | IntegerField      | reviewer score for price (1–5)     |
| `quality`        | IntegerField      | reviewer score for quality (1–5)   |
| `website`        | IntegerField      | reviewer score for website (1–5)   |
| `created_at`     | DateTimeField     |                                    |

> **Note:** `reviews` uses a **Generic Foreign Key** (polymorphic relation).  
> Use Django's `ContentType` framework: `reviewable_type` stores the model name, `reviewable_id` stores the PK.

---

### 16. `product_countries` (pivot table)

| Column       | Type          | Notes                      |
|--------------|---------------|----------------------------|
| `id`         | Integer (PK)  |                            |
| `product_id` | FK → products |                            |
| `country_id` | FK → countries|                            |

### 17. `countries`

| Column | Type         | Notes |
|--------|--------------|-------|
| `id`   | Integer (PK) |       |
| `name` | CharField    |       |

---

## The Task

### Part 1 — Define the Models (30 min)

Create Django models for **all tables above** with correct:
- Field types
- ForeignKey relationships and `related_name`
- ManyToMany for `product_countries`
- GenericForeignKey on `Review`

---

### Part 2 — Write the Filter QuerySet (main challenge)

Implement a function with this signature:

```python
def product_filter(filters: dict, lang: str = 'en') -> QuerySet:
    ...
```

The function must:

#### 2.1 — Hard filters (always applied)
```
products.status = 'published'
products.active = True
```

#### 2.2 — Existence filters (use `filter()` with joins, NOT subqueries)

| Condition | Table to join | Column condition |
|---|---|---|
| Has translation in requested locale | `product_translations` | `locale = lang` |
| Has active category | `categories` | `active = True` |
| Has approved shop | `shops` | `status = 'approved'` |
| Has available stock | `stocks` | `quantity > 0 AND price > 0` |

#### 2.3 — Dynamic filters from `filters` dict

| Filter key       | Behavior                                                                 |
|------------------|--------------------------------------------------------------------------|
| `country_id`     | Filter to products linked to this country (via `product_countries`)      |
| `category_id`    | Filter by `products.category_id`                                         |
| `brand_id`       | Filter by `products.brand_id`                                            |
| `shop_id`        | Filter by `products.shop_id`                                             |
| `range`          | Price range as `[min, max]` — filter stocks where `price` is in range   |
| `column`         | Column name to sort by (e.g. `'created_at'`, `'min_price'`)             |
| `sort`           | Sort direction: `'asc'` or `'desc'`                                      |
| `search`         | Text search on `product_translations.title` (locale-specific)            |
| `withstockzero`  | If `True`, include products with `quantity = 0` (but still `price > 0`) |

#### 2.4 — Annotations (must use Django `annotate()`)

| Annotation name         | What it computes                                  |
|-------------------------|---------------------------------------------------|
| `reviews_count`         | Count of all reviews for this product             |
| `reviews_avg_rating`    | Average of `reviews.rating`                       |
| `reviews_sum_price`     | Sum of `reviews.price`                            |
| `reviews_sum_quality`   | Sum of `reviews.quality`                          |
| `reviews_sum_website`   | Sum of `reviews.website`                          |

> Use Django's `Count`, `Avg`, `Sum` from `django.db.models`.  
> All annotations must be scoped to the product's own reviews only (not all reviews in the table).

#### 2.5 — Eager loading (use `select_related` and `prefetch_related`)

Load the following in a **single database round-trip strategy** (no N+1 queries):

| Relationship                      | Type              |
|-----------------------------------|-------------------|
| `translation` (locale-filtered)   | `Prefetch`        |
| `stocks` (quantity > 0, price > 0)| `Prefetch`        |
| `stocks → stock_extras`           | nested `Prefetch` |
| `stocks → stock_extras → extra → translation` (locale-filtered) | nested `Prefetch` |
| `stocks → discount`               | nested `Prefetch` |
| `unit`                            | `select_related`  |
| `unit → translation` (locale-filtered) | `Prefetch`   |
| `shop → translation` (locale-filtered) | `Prefetch`   |
| `category`                        | `select_related`  |
| `brand`                           | `select_related`  |
| `galleries`                       | `Prefetch`        |
| `reviews` (id, reviewable_id, reviewable_type, rating, price, quality, website only) | `Prefetch` |

#### 2.6 — Pagination

Implement manual pagination using Django's `Paginator`:

```python
from django.core.paginator import Paginator

per_page = filters.get('per_page', 15)
page     = filters.get('page', 1)

paginator = Paginator(queryset, per_page)
page_obj  = paginator.get_page(page)
```

Return a dict with:
```python
{
    'data':         list(page_obj),
    'current_page': page_obj.number,
    'last_page':    paginator.num_pages,
    'per_page':     per_page,
    'total':        paginator.count,
    'from':         # first index on current page (0 if empty)
    'to':           # last index on current page (0 if empty)
}
```

---

### Part 3 — Query Count Test (bonus)

Write a test using Django's `assertNumQueries` or `connection.queries` that proves your implementation does **not** produce more than **5 database queries** regardless of how many products are returned.

```python
from django.test import TestCase
from django.db import connection

class ProductFilterTest(TestCase):
    def test_no_n_plus_one(self):
        # seed 20 products with all relations
        # ...
        with self.assertNumQueries(5):  # aim for ≤ 5
            result = product_filter({'page': 1, 'per_page': 15}, lang='en')
            list(result['data'])  # force evaluation
```

---

## Hints

1. **Filtering with joins:** Use `filter(translations__locale=lang)` — Django handles the JOIN automatically. Add `.distinct()` if you get duplicate products.

2. **Scoped annotations:** When annotating reviews, you need a `Case/When` or a filtered `Count`:
   ```python
   from django.db.models import Count, Q
   annotate(reviews_count=Count('reviews', filter=Q(reviews__reviewable_type='product')))
   ```

3. **Locale-specific Prefetch:**
   ```python
   from django.db.models import Prefetch
   Prefetch(
       'translations',
       queryset=ProductTranslation.objects.filter(locale=lang).only('id', 'product_id', 'locale', 'title'),
       to_attr='translation_cache'
   )
   ```

4. **Conditional stock filter:**
   ```python
   stock_qs = Stock.objects.filter(price__gt=0)
   if not with_stock_zero:
       stock_qs = stock_qs.filter(quantity__gt=0)
   else:
       stock_qs = stock_qs.filter(quantity=0)
   ```

5. **Chaining `.only()` on prefetch querysets** reduces the data pulled from DB significantly — use it on reviews and translations.

---

## Deliverables

- [ ] `models.py` — all models defined
- [ ] `filters.py` or `repository.py` — the `product_filter()` function
- [ ] `tests.py` — the N+1 test (bonus)

---

## Evaluation Criteria

| Criterion                        | Points |
|----------------------------------|--------|
| Correct models and relationships | 20     |
| All hard + dynamic filters work  | 25     |
| All 5 annotations correct        | 20     |
| No N+1 queries (verified by test)| 20     |
| Pagination dict matches spec     | 15     |
| **Total**                        | **100**|
