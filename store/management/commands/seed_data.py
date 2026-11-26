import os
import json
from decimal import Decimal
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.conf import settings
from store.models import Category, Product, CartItem, Order, OrderItem


class Command(BaseCommand):
    help = 'Seeds database with categories and 20 Lovable reference brass products, admin user and sample orders'

    def handle(self, *args, **options):
        self.stdout.write("Clearing and reseeding with 20 Lovable products...")

        CartItem.objects.all().delete()
        OrderItem.objects.all().delete()
        Product.objects.all().delete()
        Category.objects.all().delete()

        categories_data = [
            ("Kalash", "kalash", "Sacred pure brass kalash and holy lota vessels for temple rituals and pooja ceremonies.", 1),
            ("Glasses", "glasses", "Authentic heavy-gauge brass tumblers and glasses for holy water, prasad, and ayurvedic drinking.", 2),
            ("Plates & Thali", "plates-thali", "Handcrafted pure brass pooja plates, bhog thalis, and offering platters.", 3),
            ("Kauto", "kauto", "Traditional Bengali gaachh kouto and sindoor dani containers with ornate brass lids.", 4),
            ("Diya", "diya", "Auspicious pure brass Kuber diyas, deepaks, and ritual lamps with engraved borders.", 5),
            ("Amra Pallav", "amra-pallav", "Handmade auspicious brass mango leaves (Amra Pallav) for sacred kalash sthapana.", 6),
        ]

        cat_objs = {}
        for name, slug, desc, order in categories_data:
            cat = Category.objects.create(name=name, slug=slug, description=desc, order=order)
            cat_objs[name.lower()] = cat

        catalog_path = os.path.join(settings.BASE_DIR, 'lovable_catalog_local.json')
        if not os.path.exists(catalog_path):
            catalog_path = os.path.join(settings.BASE_DIR, 'lovable_catalog.json')

        with open(catalog_path, 'r', encoding='utf-8') as f:
            products_data = json.load(f)

        for p in products_data:
            cat = cat_objs.get(p["category"].lower(), list(cat_objs.values())[0])
            badge = p.get("badge")
            is_new = (badge == "NEW") or (p["id"] in [1, 2, 7, 14, 15, 18, 20])
            is_bestseller = (badge == "BESTSELLER") or (p["id"] in [3, 10, 11, 12])
            is_featured = (p["id"] in [1, 2, 3, 4, 11, 12, 14, 15, 18, 20])

            Product.objects.create(
                name=p["title"],
                category=cat,
                subtitle_spec=p.get("subtitle", ""),
                price=Decimal(str(p["selling_price_num"])),
                original_price=Decimal(str(p["original_price_num"])),
                static_image=p.get("local_image_path", ""),
                description=f"Handcrafted 100% pure brass {p['title']}. {p.get('subtitle', '')}. Certified heavyweight brass for temple sanctity.",
                material="100% Pure Brass (Peetal)",
                stock=50,
                is_available=True,
                is_new=is_new,
                is_bestseller=is_bestseller,
                is_featured=is_featured
            )

        # Ensure admin superuser exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@krpeetal.in', 'admin123')
            self.stdout.write(self.style.SUCCESS("Created admin user: admin / admin123"))

        self.stdout.write(self.style.SUCCESS(f"Successfully seeded {Category.objects.count()} categories and {Product.objects.count()} products!"))
