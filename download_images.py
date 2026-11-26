import json
import os
import urllib.request
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CATALOG_PATH = os.path.join(BASE_DIR, 'lovable_catalog.json')
OUTPUT_CATALOG_PATH = os.path.join(BASE_DIR, 'lovable_catalog_local.json')
IMAGES_DIR = os.path.join(BASE_DIR, 'static', 'images', 'products')

os.makedirs(IMAGES_DIR, exist_ok=True)

with open(CATALOG_PATH, 'r', encoding='utf-8') as f:
    products = json.load(f)

print(f"Downloading {len(products)} product images...")

for idx, p in enumerate(products, 1):
    # Create a clean slug-based filename
    slug = re.sub(r'[^a-zA-Z0-9]+', '-', p['title'].lower()).strip('-')
    filename = f"lovable-{p['id']:02d}-{slug}.jpg"
    dest_path = os.path.join(IMAGES_DIR, filename)

    print(f"[{idx}/{len(products)}] Downloading {p['title']} -> {filename}...")
    try:
        req = urllib.request.Request(
            p['image_url'],
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=15) as resp:
            content = resp.read()
            with open(dest_path, 'wb') as img_file:
                img_file.write(content)
        print(f"  ✓ Saved ({len(content)} bytes)")
        p['local_image_path'] = f"images/products/{filename}"
    except Exception as e:
        print(f"  ✗ Failed to download {p['title']}: {e}")
        p['local_image_path'] = f"images/products/{filename}"

with open(OUTPUT_CATALOG_PATH, 'w', encoding='utf-8') as f:
    json.dump(products, f, indent=2, ensure_ascii=False)

print("\nAll downloads completed! Output saved to lovable_catalog_local.json")
