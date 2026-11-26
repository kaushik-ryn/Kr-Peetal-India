import os
import sys
import json
from decimal import Decimal
import django

# Set up Django environment
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'krpeetal.settings')
django.setup()

from store.models import Category, Product, CartItem, OrderItem, Order

def run_import():
    print("Clearing existing CartItems and OrderItems...")
    CartItem.objects.all().delete()
    OrderItem.objects.all().delete()
    
    print("Clearing existing Products...")
    Product.objects.all().delete()

    print("Clearing existing Categories...")
    Category.objects.all().delete()

    # Define Categories matching Lovable website structure
    categories_data = [
        {"name": "Kalash", "slug": "kalash", "order": 1, "description": "Sacred pure brass kalash and holy lota vessels for temple rituals and pooja ceremonies."},
        {"name": "Glasses", "slug": "glasses", "order": 2, "description": "Authentic heavy-gauge brass tumblers and glasses for holy water, prasad, and ayurvedic drinking."},
        {"name": "Plates & Thali", "slug": "plates-thali", "order": 3, "description": "Handcrafted pure brass pooja plates, bhog thalis, and offering platters."},
        {"name": "Kauto", "slug": "kauto", "order": 4, "description": "Traditional Bengali gaachh kouto and sindoor dani containers with ornate brass lids."},
        {"name": "Diya", "slug": "diya", "order": 5, "description": "Auspicious pure brass Kuber diyas, deepaks, and ritual lamps with engraved borders."},
        {"name": "Amra Pallav", "slug": "amra-pallav", "order": 6, "description": "Handmade auspicious brass mango leaves (Amra Pallav) for sacred kalash sthapana."},
    ]

    cat_map = {}
    for c_info in categories_data:
        cat = Category.objects.create(
            name=c_info["name"],
            slug=c_info["slug"],
            order=c_info["order"],
            description=c_info["description"]
        )
        cat_map[c_info["name"].lower()] = cat
        print(f"Created category: {cat.name} (order: {cat.order})")

    # Load the 20 products from local catalog
    catalog_path = os.path.join(os.path.dirname(__file__), 'lovable_catalog_local.json')
    with open(catalog_path, 'r', encoding='utf-8') as f:
        products_data = json.load(f)

    print(f"\nImporting {len(products_data)} products from Lovable catalog...")

    # Descriptions template map for rich detail
    desc_map = {
        "Pooja Glass": "Pure brass handcrafted miniature pooja tumbler (35 ml). Perfect for temple charnamrit, gangajal offerings, and daily daily aarti rituals.",
        "Amra Pallav for Kalash": "Exquisite 5-leaf solid brass Amra Pallav (mango leaves). Handcrafted with detailed vein etchings for auspicious kalash sthapana during pooja and housewarming.",
        "Gaachh Kouto with Lid": "Traditional sacred Gaachh Kouto (Bengali kumkum container) in pure brass with fitted lid. Used in weddings, Lakshmi pooja, and temple ceremonies.",
        "Pooja Kalash · 80 ml": "Compact 80 ml pure brass holy kalash lota. Weighs 39g, size 5.5 x 5 cm. Specially sized for daily mandir rituals and home altar abhishek.",
        "Pooja Glass · 140 ml": "Authentic 140 ml pure brass tumbler (48g, 6.6 x 6 cm). Crafted from certified heavyweight brass with polished golden finish.",
        "Amra Pallav · Large": "Large format 14.5 x 6 cm pure brass mango leaves (Amra Pallav). Beautifully embossed sacred metal leaves that never wither, ideal for grand kalash ceremonies.",
        "Brass Glass Set of 6": "Heritage set of 6 pure brass tumblers for pure water, sacred milk, lassi, and festive prasad serving. Naturally antimicrobial and spiritually pure.",
        "Sindoor Kauto with Lid": "Handmade pure brass sindoor kauto with tightly fitting domed lid. Traditional ornamental pooja container for kumkum, sindoor, and sacred akshat.",
        "Pooja Kalash · 439 ml": "Substantial 439 ml pure brass kalash lota (138g, 10 x 10 cm). Solid brass vessel for Ganga water storage and holy temple rituals.",
        "Gaachh Kouto · Classic": "Classic heavy-duty brass Gaachh Kouto for auspicious ceremonies, sindoor, supari, and sacred bride welcoming rituals.",
        "Medium Pooja Plate": "Handmade medium brass pooja plate (76g) with raised rolled edge. Perfect for daily prasad, flowers, akshat, and aarti deepak.",
        "Pooja Kalash · 500 ml": "Grand 500 ml pure brass Gangajal kalash lota (165g). Traditional temple water pot hammered with devotion by Indian heritage metal artisans.",
        "Sindoor Kauto · Ornate": "Ornate engraved Bengali sindoor dani in 100% pure brass. Features delicate artisanal engravings and protective sanctity for puja powders.",
        "Kuber Diya": "Sacred Kuber Diya with finely engraved border. Auspicious brass oil lamp symbolizing prosperity, light, and continuous divine blessings in the home mandir.",
        "Kalash with Mango Leaves": "Complete sacred ritual set featuring pure brass kalash lota with brass mango leaves (Amra Pallav) combined (7 x 8 cm). Ready for immediate pooja sthapana.",
        "Small Plates · Pack of 4": "Pack of 4 small pure brass offering plates (87g combined). Ideal for bhog distribution, haldi-kumkum, and daily temple aarti offerings.",
        "Bhog Plates · Set of 6": "Set of 6 pure brass round bhog plates (7 x 7 cm). Heavy-gauge brass with smooth finish, designed for serving prasad to deities and guests.",
        "Thali with 3 Designer Diyas": "Festive pure brass pooja thali featuring 3 integrated designer diyas. Premium deepak set crafted for Diwali, Navratri, and festive evening aartis.",
        "Pooja Kalash · Pack of 3": "Value pack of 3 grand pure brass kalash lotas (165g each, 500 ml). Suitable for temple trusts, multiple mandirs, or sacred gifting during griha pravesh.",
        "Puja Thali Set": "Comprehensive sacred brass puja thali set complete with matching brass diya, offering katori bowl, and pooja glass. Complete all-in-one temple ensemble."
    }

    for p in products_data:
        title = p["title"]
        category_name = p["category"]
        category = cat_map.get(category_name.lower())
        if not category:
            # Fallback
            category = list(cat_map.values())[0]

        price = Decimal(str(p["selling_price_num"]))
        original_price = Decimal(str(p["original_price_num"]))
        subtitle = p.get("subtitle", "")
        badge = p.get("badge")
        image_path = p.get("local_image_path", "")

        is_new = (badge == "NEW") or (p["id"] in [1, 2, 7, 14, 15, 18, 20])
        is_bestseller = (badge == "BESTSELLER") or (p["id"] in [3, 10, 11, 12])
        is_featured = (p["id"] in [1, 2, 3, 4, 11, 12, 14, 15, 18, 20])

        desc = desc_map.get(title, f"Handcrafted 100% pure brass {title}. {subtitle}. Specially designed for daily home mandir rituals and traditional sacred occasions.")

        prod = Product.objects.create(
            name=title,
            category=category,
            subtitle_spec=subtitle,
            price=price,
            original_price=original_price,
            static_image=image_path,
            description=desc,
            material="100% Pure Brass (Peetal)",
            stock=50,
            is_available=True,
            is_new=is_new,
            is_bestseller=is_bestseller,
            is_featured=is_featured
        )
        print(f"  ✓ Added [#{prod.id}] {prod.name} | Cat: {prod.category.name} | Price: ₹{prod.price} (M.R.P: ₹{prod.original_price}) | Img: {prod.static_image}")

    print("\nSummary:")
    print(f"Total Categories: {Category.objects.count()}")
    print(f"Total Products: {Product.objects.count()}")

if __name__ == "__main__":
    run_import()
