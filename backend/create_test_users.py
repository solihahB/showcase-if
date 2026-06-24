import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from users.models import User

users_data = [
    {"email": "mahasiswa@mhs.kampus.ac.id", "first_name": "Test", "last_name": "Mahasiswa", "role": "MAHASISWA", "password": "password123", "nim_nip": "06400210001"},
    {"email": "dosen@kampus.ac.id", "first_name": "Test", "last_name": "Dosen", "role": "DOSEN", "password": "password123", "nim_nip": "123456789"},
    {"email": "tendik@kampus.ac.id", "first_name": "Test", "last_name": "Tendik", "role": "TENDIK", "password": "password123", "nim_nip": "987654321"},
]

for ud in users_data:
    if not User.objects.filter(email=ud['email']).exists():
        User.objects.create_user(**ud)
        print(f"Created: {ud['email']}")
    else:
        print(f"Already exists: {ud['email']}")

if not User.objects.filter(email="admin@kampus.ac.id").exists():
    User.objects.create_superuser(email="admin@kampus.ac.id", password="adminpassword", first_name="Super", last_name="Admin")
    print("Created: admin@kampus.ac.id")
else:
    print("Already exists: admin@kampus.ac.id")
