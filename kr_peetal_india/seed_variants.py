import os
import sys
from decimal import Decimal
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'krpeetal.settings')
django.setup()

from store.models import Product, ProductVariant

def seed_variants():
    print("Seeding size variants for all products based on reference specifications...")
    ProductVariant.objects.all().delete()

    # 1. Amra Pallav (Screenshot 1)
    # Sizes: 4 cm, 5 cm, 7 cm, 8 cm
    amra_products = Product.objects.filter(name__icontains="Amra Pallav")
    amra_variants = [
        {"size": "4 cm", "price": Decimal("389.00"), "mrp": Decimal("1299.00"), "spec": "Compact · 4 × 4 cm", "is_default": False, "order": 1},
        {"size": "5 cm", "price": Decimal("389.00"), "mrp": Decimal("1299.00"), "spec": "Standard · 5 × 5 cm", "is_default": True, "order": 2},
        {"size": "7 cm", "price": Decimal("414.00"), "mrp": Decimal("1299.00"), "spec": "Medium · 7 × 7 cm", "is_default": False, "order": 3},
        {"size": "8 cm", "price": Decimal("437.00"), "mrp": Decimal("1299.00"), "spec": "Large · 8 × 8 cm", "is_default": False, "order": 4},
    ]
    for p in amra_products:
        for v in amra_variants:
            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=v["is_default"],
                order=v["order"]
            )
        print(f"  ✓ Added 4 sizes to {p.name}")

    # 2. Pooja Glass (Screenshot 2)
    # Sizes: 35 ml, 45 ml, 65 ml, 80 ml, 100 ml, 116 ml, 140 ml
    glass_products = Product.objects.filter(name__icontains="Pooja Glass")
    glass_variants = [
        {"size": "35 ml", "price": Decimal("299.00"), "mrp": Decimal("1299.00"), "spec": "35 ml · small brass tumbler (32 g)", "is_default": True, "order": 1},
        {"size": "45 ml", "price": Decimal("379.00"), "mrp": Decimal("999.00"), "spec": "45 ml · 4.8 × 4.5 cm (36 g)", "is_default": False, "order": 2},
        {"size": "65 ml", "price": Decimal("389.00"), "mrp": Decimal("999.00"), "spec": "65 ml · 5.2 × 5 cm (40 g)", "is_default": False, "order": 3},
        {"size": "80 ml", "price": Decimal("399.00"), "mrp": Decimal("999.00"), "spec": "80 ml · 5.8 × 5.3 cm (44 g)", "is_default": False, "order": 4},
        {"size": "100 ml", "price": Decimal("419.00"), "mrp": Decimal("999.00"), "spec": "100 ml · 6.2 × 5.6 cm (46 g)", "is_default": False, "order": 5},
        {"size": "116 ml", "price": Decimal("429.00"), "mrp": Decimal("999.00"), "spec": "116 ml · 6.4 × 5.8 cm (47 g)", "is_default": False, "order": 6},
        {"size": "140 ml", "price": Decimal("439.00"), "mrp": Decimal("999.00"), "spec": "140 ml · 6.6 × 6 cm (48 g)", "is_default": False, "order": 7},
    ]
    for p in glass_products:
        for v in glass_variants:
            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=(v["size"] == "140 ml" if "140" in p.name else v["is_default"]),
                order=v["order"]
            )
        print(f"  ✓ Added 7 sizes to {p.name}")

    # 3. Pooja Kalash (Screenshot 3)
    # Sizes: 80 ml, 90 ml, 110 ml, 166 ml, 213 ml, 266 ml, 340 ml, 439 ml, 500 ml
    kalash_products = Product.objects.filter(name__icontains="Kalash").exclude(name__icontains="Mango").exclude(name__icontains="Amra")
    kalash_variants = [
        {"size": "80 ml", "price": Decimal("499.00"), "mrp": Decimal("1699.00"), "spec": "80 ml · 5.5 × 5 cm (39 g)", "is_default": True, "order": 1},
        {"size": "90 ml", "price": Decimal("549.00"), "mrp": Decimal("1699.00"), "spec": "90 ml · 6 × 5.5 cm (45 g)", "is_default": False, "order": 2},
        {"size": "110 ml", "price": Decimal("599.00"), "mrp": Decimal("1699.00"), "spec": "110 ml · 6.5 × 6 cm (52 g)", "is_default": False, "order": 3},
        {"size": "166 ml", "price": Decimal("649.00"), "mrp": Decimal("1699.00"), "spec": "166 ml · 7 × 6.8 cm (70 g)", "is_default": False, "order": 4},
        {"size": "213 ml", "price": Decimal("699.00"), "mrp": Decimal("1699.00"), "spec": "213 ml · 7.5 × 7.2 cm (85 g)", "is_default": False, "order": 5},
        {"size": "266 ml", "price": Decimal("749.00"), "mrp": Decimal("1699.00"), "spec": "266 ml · 8.2 × 8 cm (100 g)", "is_default": False, "order": 6},
        {"size": "340 ml", "price": Decimal("799.00"), "mrp": Decimal("1699.00"), "spec": "340 ml · 9 × 8.8 cm (115 g)", "is_default": False, "order": 7},
        {"size": "439 ml", "price": Decimal("849.00"), "mrp": Decimal("1699.00"), "spec": "439 ml · 10 × 10 cm (138 g)", "is_default": False, "order": 8},
        {"size": "500 ml", "price": Decimal("999.00"), "mrp": Decimal("2999.00"), "spec": "500 ml · 11 × 11 cm (165 g)", "is_default": False, "order": 9},
    ]
    for p in kalash_products:
        if "Pack of 3" in p.name:
            continue
        for v in kalash_variants:
            is_def = False
            if "80" in p.name and v["size"] == "80 ml":
                is_def = True
            elif "439" in p.name and v["size"] == "439 ml":
                is_def = True
            elif "500" in p.name and v["size"] == "500 ml":
                is_def = True
            elif "80" not in p.name and "439" not in p.name and "500" not in p.name and v["size"] == "80 ml":
                is_def = True

            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=is_def,
                order=v["order"]
            )
        print(f"  ✓ Added 9 sizes to {p.name}")

    # 4. Sindoor Kauto (Screenshot 4)
    # Sizes: Small, Medium
    sindoor_products = Product.objects.filter(name__icontains="Sindoor Kauto")
    sindoor_variants = [
        {"size": "Small", "price": Decimal("499.00"), "mrp": Decimal("1299.00"), "spec": "Small · Dia 6 cm × H 5.5 cm", "is_default": True, "order": 1},
        {"size": "Medium", "price": Decimal("549.00"), "mrp": Decimal("1299.00"), "spec": "Medium · Dia 8 cm × H 7 cm", "is_default": False, "order": 2},
    ]
    for p in sindoor_products:
        for v in sindoor_variants:
            is_def = (v["size"] == "Medium") if "Ornate" in p.name else (v["size"] == "Small")
            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=is_def,
                order=v["order"]
            )
        print(f"  ✓ Added 2 sizes to {p.name}")

    # 5. Gaachh Kouto (Screenshot 5)
    # Sizes: Medium, Large
    gaachh_products = Product.objects.filter(name__icontains="Gaachh Kouto")
    gaachh_variants = [
        {"size": "Medium", "price": Decimal("739.00"), "mrp": Decimal("1299.00"), "spec": "Medium · Height 12 cm", "is_default": False, "order": 1},
        {"size": "Large", "price": Decimal("779.00"), "mrp": Decimal("1299.00"), "spec": "Large · Height 16 cm", "is_default": True, "order": 2},
    ]
    for p in gaachh_products:
        for v in gaachh_variants:
            is_def = (v["size"] == "Medium") if "Lid" in p.name else (v["size"] == "Large")
            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=is_def,
                order=v["order"]
            )
        print(f"  ✓ Added 2 sizes to {p.name}")

    # 6. Other popular items: Diya, Plates, Sets
    diya_products = Product.objects.filter(name__icontains="Kuber Diya")
    diya_variants = [
        {"size": "Small (5 cm)", "price": Decimal("299.00"), "mrp": Decimal("1499.00"), "spec": "Small · 5 × 5 cm oil deepak", "is_default": False, "order": 1},
        {"size": "Standard (6.5 cm)", "price": Decimal("399.00"), "mrp": Decimal("1999.00"), "spec": "Standard · 6.5 × 6 cm oil lamp", "is_default": True, "order": 2},
        {"size": "Large (8 cm)", "price": Decimal("499.00"), "mrp": Decimal("2299.00"), "spec": "Large · 8 × 7.5 cm akhand deepak", "is_default": False, "order": 3},
    ]
    for p in diya_products:
        for v in diya_variants:
            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=v["is_default"],
                order=v["order"]
            )
        print(f"  ✓ Added 3 sizes to {p.name}")

    plate_products = Product.objects.filter(name__icontains="Medium Pooja Plate")
    plate_variants = [
        {"size": "6 inch", "price": Decimal("299.00"), "mrp": Decimal("999.00"), "spec": "Small · Dia 15 cm (58 g)", "is_default": False, "order": 1},
        {"size": "8 inch", "price": Decimal("399.00"), "mrp": Decimal("1299.00"), "spec": "Medium · Dia 20 cm (76 g)", "is_default": True, "order": 2},
        {"size": "10 inch", "price": Decimal("549.00"), "mrp": Decimal("1599.00"), "spec": "Large · Dia 25 cm (110 g)", "is_default": False, "order": 3},
    ]
    for p in plate_products:
        for v in plate_variants:
            ProductVariant.objects.create(
                product=p,
                size_label=v["size"],
                price=v["price"],
                original_price=v["mrp"],
                subtitle_spec=v["spec"],
                is_default=v["is_default"],
                order=v["order"]
            )
        print(f"  ✓ Added 3 sizes to {p.name}")

    total_variants = ProductVariant.objects.count()
    print(f"\nDone! Successfully created {total_variants} size variants across products.")

if __name__ == "__main__":
    seed_variants()
