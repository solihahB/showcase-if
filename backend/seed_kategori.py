import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from showcase.models import Kategori
from django.utils.text import slugify

kategori_list = [
    "Capstone",
    "Tugas Akhir",
    "Magang",
    "Studi Independen"
]

for kat in kategori_list:
    slug = slugify(kat)
    obj, created = Kategori.objects.get_or_create(
        nama=kat,
        defaults={'slug': slug}
    )
    if created:
        print(f"Created kategori: {kat}")
    else:
        print(f"Kategori already exists: {kat}")

print("Seeding Kategori Selesai.")
