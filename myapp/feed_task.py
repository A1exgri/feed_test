from datetime import datetime
import xml.etree.ElementTree as ET

CATEGORIES = [
    {
        "id": 1,
        "name": "Чай",
        "is_active": True,
    },
    {
        "id": 2,
        "name": "Посуда",
        "is_active": True,
    },
    {
        "id": 3,
        "name": "Подарочные наборы",
        "is_active": False,
    },
]


PRODUCTS = [
    {
        "id": 101,
        "name": 'Чай "Лес & травы" <сбор №1>',
        "slug": "les-i-travy",
        "category_id": 1,
        "price": "490.00",
        "old_price": "590.00",
        "stock": 12,
        "description": "Вкус: мята & чабрец > классический чай",
        "image_url": "https://example.test/media/tea-101.jpg",
        "is_active": True,
    },
    {
        "id": 102,
        "name": "Чайник стеклянный",
        "slug": "glass-teapot",
        "category_id": 2,
        "price": "1500.00",
        "old_price": "1400.00",
        "stock": 0,
        "description": "Стеклянный чайник объёмом 800 мл",
        "image_url": "https://example.test/media/teapot-102.jpg",
        "is_active": True,
    },
    {
        "id": 103,
        "name": "Скрытый товар",
        "slug": "hidden-product",
        "category_id": 1,
        "price": "350.00",
        "old_price": None,
        "stock": 5,
        "description": "Товар отключён администратором",
        "image_url": "https://example.test/media/product-103.jpg",
        "is_active": False,
    },
    {
        "id": 104,
        "name": "Пробник чая",
        "slug": "tea-sample",
        "category_id": 1,
        "price": "0.00",
        "old_price": None,
        "stock": 30,
        "description": "Бесплатный пробник",
        "image_url": "https://example.test/media/product-104.jpg",
        "is_active": True,
    },
    {
        "id": 105,
        "name": "Чашка фарфоровая",
        "slug": "porcelain-cup",
        "category_id": 2,
        "price": "700.00",
        "old_price": "900.00",
        "stock": 4,
        "description": "Фарфоровая чашка",
        "image_url": None,
        "is_active": True,
    },
    {
        "id": 106,
        "name": "Подарочный набор",
        "slug": "gift-set",
        "category_id": 3,
        "price": "2500.00",
        "old_price": "3000.00",
        "stock": 2,
        "description": "Товар находится в неактивной категории",
        "image_url": "https://example.test/media/product-106.jpg",
        "is_active": True,
    },
    {
        "id": 107,
        "name": "Чай улун молочный",
        "slug": "milk-oolong",
        "category_id": 1,
        "price": "700.50",
        "old_price": None,
        "stock": 3,
        "description": "",
        "image_url": "https://example.test/media/product-107.jpg",
        "is_active": True,
    },
]


def build_yml(products, categories, generated_at):
    date_str = generated_at.strftime("%Y-%m-%d %H:%M")

    active_cat_ids = {c["id"] for c in categories if c.get("is_active")}

    valid_products = []

    for p in products:
        if not isinstance(p, dict):
            continue

        # Активен ли товар
        if not p.get("is_active"):
            continue

        cat_id = p.get("category_id")
        if cat_id not in active_cat_ids:
            continue

        name = p.get("name")
        if not name or not str(name).strip():
            continue

        price_raw = p.get("price")
        try:
            price_val = float(price_raw)
        except (ValueError, TypeError):
            continue
        if price_val <= 0:
            continue

        img_url = p.get("image_url")
        if not img_url or not str(img_url).startswith(("http://", "https://")):
            continue

        valid_products.append(p)

    valid_products.sort(key=lambda x: x["id"])

    seen_cats = set()
    feed_categories = []
    for c in categories:
        if c["id"] not in seen_cats and any(prod.get("category_id") == c["id"] for prod in valid_products):
            feed_categories.append(c)
            seen_cats.add(c["id"])

    root = ET.Element("yml_catalog", {"date": date_str})
    shop = ET.SubElement(root, "shop")

    ET.SubElement(shop, "name").text = "Test Shop"
    ET.SubElement(shop, "company").text = "Test Company"
    ET.SubElement(shop, "url").text = "https://example.test"

    currencies = ET.SubElement(shop, "currencies")
    ET.SubElement(currencies, "currency", {"id": "RUB", "rate": "1"})

    cats_elem = ET.SubElement(shop, "categories")
    for cat in feed_categories:
        ET.SubElement(cats_elem, "category", {"id": str(cat["id"])}) \
            .text = cat["name"]

    offers_elem = ET.SubElement(shop, "offers")

    for product in valid_products:
        price_val = float(product["price"])
        stock = product.get("stock", 0)

        available = "true" if stock > 0 else "false"
        offer = ET.SubElement(offers_elem, "offer", {"id": str(product["id"]), "available": available})

        slug = product.get("slug", "")
        ET.SubElement(offer, "url").text = f"https://example.test/products/{slug}/"

        ET.SubElement(offer, "price").text = f"{price_val:.2f}"

        old_price_raw = product.get("old_price")
        if old_price_raw is not None:
            try:
                old_price_val = float(old_price_raw)
                if old_price_val > 0 and old_price_val > price_val:
                    ET.SubElement(offer, "oldprice").text = f"{old_price_val:.2f}"
            except (ValueError, TypeError):
                pass

        ET.SubElement(offer, "currencyId").text = "RUB"
        ET.SubElement(offer, "categoryId").text = str(product["category_id"])

        if img_url:
            ET.SubElement(offer, "picture").text = img_url

        ET.SubElement(offer, "name").text = str(product["name"])

        desc = product.get("description")
        if desc:
            ET.SubElement(offer, "description").text = str(desc)

    xml_bytes = ET.tostring(root, encoding="utf-8", method="xml")
    return '<?xml version="1.0" encoding="UTF-8"?>\n' + xml_bytes.decode("utf-8")
