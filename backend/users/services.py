import re
import jwt
from datetime import datetime, timedelta
from django.conf import settings
from django.contrib.auth import authenticate
from django.core.exceptions import ValidationError
from users.models import User

# Validasi Domain Email
# Mahasiswa: @mhs.kampus.ac.id (atau *.mhs.kampus.ac.id)
# Dosen/Tendik/Admin: @kampus.ac.id
DOMAIN_MAHASISWA_REGEX = r'^[a-zA-Z0-9._%+-]+@mhs\.kampus\.ac\.id$'
DOMAIN_DOSEN_TENDIK_REGEX = r'^[a-zA-Z0-9._%+-]+@kampus\.ac\.id$'

def validate_campus_email(email: str, role: str) -> bool:
    """
    Validasi email institusi berdasarkan role pengguna.
    """
    email = email.lower().strip()
    if role == User.Role.MAHASISWA:
        if not re.match(DOMAIN_MAHASISWA_REGEX, email):
            raise ValidationError(
                "Registrasi Mahasiswa wajib menggunakan email kampus berdomain @mhs.kampus.ac.id"
            )
    elif role in [User.Role.DOSEN, User.Role.TENDIK, User.Role.ADMIN]:
        if not re.match(DOMAIN_DOSEN_TENDIK_REGEX, email):
            raise ValidationError(
                f"Registrasi Dosen/Tendik/Admin wajib menggunakan email kampus berdomain @kampus.ac.id"
            )
    else:
        raise ValidationError("Role tidak valid.")
    return True

def generate_tokens(user: User) -> dict:
    """
    Membuat token JWT untuk user yang berhasil terautentikasi.
    """
    access_token_payload = {
        'user_id': user.id,
        'email': user.email,
        'role': user.role,
        'exp': datetime.utcnow() + timedelta(days=1), # Expire dalam 24 jam
        'iat': datetime.utcnow()
    }
    
    refresh_token_payload = {
        'user_id': user.id,
        'exp': datetime.utcnow() + timedelta(days=7), # Expire dalam 7 hari
        'iat': datetime.utcnow()
    }
    
    access_token = jwt.encode(access_token_payload, settings.SECRET_KEY, algorithm='HS256')
    refresh_token = jwt.encode(refresh_token_payload, settings.SECRET_KEY, algorithm='HS256')
    
    return {
        'access': access_token,
        'refresh': refresh_token,
        'role': user.role,
        'email': user.email
    }

def register_user(data: dict) -> User:
    """
    Logika bisnis pendaftaran user baru dengan verifikasi email kampus.
    """
    email = data.get('email', '').strip().lower()
    role = data.get('role', User.Role.MAHASISWA)
    
    # Jalankan validasi email kampus
    validate_campus_email(email, role)
    
    if User.objects.filter(email=email).exists():
        raise ValidationError("Email sudah terdaftar.")
        
    user = User.objects.create_user(
        email=email,
        password=data.get('password'),
        first_name=data.get('first_name', ''),
        last_name=data.get('last_name', ''),
        role=role,
        nim_nip=data.get('nim_nip', ''),
        bio=data.get('bio', ''),
        linkedin_url=data.get('linkedin_url', ''),
        github_url=data.get('github_url', '')
    )
    return user

def login_user(data: dict) -> dict:
    """
    Logika bisnis autentikasi user dan pembuatan JWT.
    """
    email = data.get('email', '').strip().lower()
    password = data.get('password')
    
    user = authenticate(username=email, password=password)
    if not user:
        raise ValidationError("Email atau password salah.")
        
    if not user.is_active:
        raise ValidationError("Akun dinonaktifkan.")
        
    return generate_tokens(user)
