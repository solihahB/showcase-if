from django.core.cache import cache
from django.core.exceptions import ValidationError, PermissionDenied
from django.shortcuts import get_object_or_404
from django.conf import settings
from showcase.models import Karya, Prestasi, Kategori, Komentar, Rating
from users.models import User
from django.utils.text import slugify

# --- UTILS CACHE INVALIDATION ---

def invalidate_karya_cache(karya_id: int = None):
    """
    Menghapus cache karya publik di Redis.
    """
    # Menghapus seluruh cache daftar karya dengan pattern matching
    cache.delete_pattern("showcase:karya:list:*")
    if karya_id:
        cache.delete(f"showcase:karya:detail:{karya_id}")

def invalidate_prestasi_cache():
    """
    Menghapus cache prestasi di Redis.
    """
    cache.delete_pattern("showcase:prestasi:list:*")

def invalidate_kategori_cache():
    """
    Menghapus cache kategori.
    """
    cache.delete("showcase:kategori:list")


# --- SERVICES KARYA ---

def create_karya(user: User, data: dict, thumbnail_file, media_file=None) -> Karya:
    """
    Membuat karya baru oleh sivitas akademika.
    """
    kategori, _ = Kategori.objects.get_or_create(
        nama=data.get('kategori_nama'),
        defaults={'slug': slugify(data.get('kategori_nama'))}
    )
    
    # Karya awal bertipe DRAFT secara default
    karya = Karya.objects.create(
        user=user,
        judul=data.get('judul'),
        deskripsi=data.get('deskripsi'),
        kategori=kategori,
        thumbnail=thumbnail_file,
        media_file=media_file,
        link_demo=data.get('link_demo'),
        link_github=data.get('link_github'),
        dosen_pembimbing=data.get('dosen_pembimbing', ''),
        status_moderasi=Karya.StatusModerasi.DRAFT
    )
    
    # Tambahkan anggota tim jika ada
    anggota_ids = data.get('anggota_tim_ids', [])
    if anggota_ids:
        anggota = User.objects.filter(id__in=anggota_ids)
        karya.anggota_tim.set(anggota)
        
    invalidate_karya_cache()
    return karya

def create_karya_as_admin(admin_user: User, target_user_id: int, data: dict, thumbnail_file, media_file=None) -> Karya:
    """
    Memungkinkan admin untuk memasukkan karya atas nama user lain (dosen/mhs/tendik).
    """
    if admin_user.role != User.Role.ADMIN:
        raise PermissionDenied("Hanya Admin yang dapat melakukan tindakan ini.")
        
    target_user = get_object_or_404(User, id=target_user_id)
    kategori, _ = Kategori.objects.get_or_create(
        nama=data.get('kategori_nama'),
        defaults={'slug': slugify(data.get('kategori_nama'))}
    )
    
    # Karya dari admin langsung PUBLISHED
    karya = Karya.objects.create(
        user=target_user,
        judul=data.get('judul'),
        deskripsi=data.get('deskripsi'),
        kategori=kategori,
        thumbnail=thumbnail_file,
        media_file=media_file,
        link_demo=data.get('link_demo'),
        link_github=data.get('link_github'),
        dosen_pembimbing=data.get('dosen_pembimbing', ''),
        status_moderasi=Karya.StatusModerasi.PUBLISHED
    )
    
    anggota_ids = data.get('anggota_tim_ids', [])
    if anggota_ids:
        anggota = User.objects.filter(id__in=anggota_ids)
        karya.anggota_tim.set(anggota)
        
    invalidate_karya_cache()
    return karya

def update_karya(user: User, karya_id: int, data: dict, thumbnail_file=None, media_file=None) -> Karya:
    """
    Mengupdate data karya. Memastikan otorisasi pemilik atau admin.
    """
    karya = get_object_or_404(Karya, id=karya_id)
    
    # Cek hak akses: pemilik, anggota tim, atau admin
    is_owner = (karya.user == user)
    is_team = karya.anggota_tim.filter(id=user.id).exists()
    is_admin = (user.role == User.Role.ADMIN)
    
    if not (is_owner or is_team or is_admin):
        raise PermissionDenied("Anda tidak memiliki hak untuk mengubah karya ini.")
        
    karya.judul = data.get('judul', karya.judul)
    karya.deskripsi = data.get('deskripsi', karya.deskripsi)
    
    if data.get('kategori_nama'):
        kategori, _ = Kategori.objects.get_or_create(
            nama=data.get('kategori_nama'),
            defaults={'slug': slugify(data.get('kategori_nama'))}
        )
        karya.kategori = kategori
        
    if thumbnail_file:
        karya.thumbnail = thumbnail_file
    if media_file:
        karya.media_file = media_file
        
    karya.link_demo = data.get('link_demo', karya.link_demo)
    karya.link_github = data.get('link_github', karya.link_github)
    karya.dosen_pembimbing = data.get('dosen_pembimbing', karya.dosen_pembimbing)
    
    # Jika diupdate sivitas akademika, kembalikan ke DRAFT untuk moderasi ulang (kecuali jika diedit oleh admin)
    if not is_admin:
        karya.status_moderasi = Karya.StatusModerasi.DRAFT
        
    karya.save()
    
    if 'anggota_tim_ids' in data:
        anggota = User.objects.filter(id__in=data.get('anggota_tim_ids', []))
        karya.anggota_tim.set(anggota)
        
    invalidate_karya_cache(karya.id)
    return karya

def delete_karya(user: User, karya_id: int):
    """
    Menghapus karya. Memastikan otorisasi pemilik atau admin.
    """
    karya = get_object_or_404(Karya, id=karya_id)
    
    is_owner = (karya.user == user)
    is_admin = (user.role == User.Role.ADMIN)
    
    if not (is_owner or is_admin):
        raise PermissionDenied("Anda tidak memiliki hak untuk menghapus karya ini.")
        
    karya.delete()
    invalidate_karya_cache(karya_id)


# --- SERVICES PRESTASI ---

def create_prestasi(user: User, data: dict, sertifikat_file=None) -> Prestasi:
    """
    Membuat prestasi baru.
    """
    prestasi = Prestasi.objects.create(
        user=user,
        judul=data.get('judul'),
        deskripsi=data.get('deskripsi'),
        tingkat=data.get('tingkat'),
        tahun=data.get('tahun'),
        sertifikat=sertifikat_file
    )
    invalidate_prestasi_cache()
    return prestasi

def create_prestasi_as_admin(admin_user: User, target_user_id: int, data: dict, sertifikat_file=None) -> Prestasi:
    """
    Membuat prestasi mewakili user lain oleh admin.
    """
    if admin_user.role != User.Role.ADMIN:
        raise PermissionDenied("Hanya Admin yang dapat melakukan tindakan ini.")
        
    target_user = get_object_or_404(User, id=target_user_id)
    prestasi = Prestasi.objects.create(
        user=target_user,
        judul=data.get('judul'),
        deskripsi=data.get('deskripsi'),
        tingkat=data.get('tingkat'),
        tahun=data.get('tahun'),
        sertifikat=sertifikat_file
    )
    invalidate_prestasi_cache()
    return prestasi


# --- SERVICES INTERAKSI (KOMENTAR & RATING) ---

def add_komentar(user: User, karya_id: int, content: str, guest_name: str = None) -> Komentar:
    """
    Menambahkan komentar ke karya. Mendukung guest & registered user.
    """
    karya = get_object_or_404(Karya, id=karya_id)
    
    if not user and not guest_name:
        raise ValidationError("Nama diperlukan untuk komentar publik/guest.")
        
    komentar = Komentar.objects.create(
        karya=karya,
        user=user,
        guest_name=guest_name if not user else None,
        content=content
    )
    
    invalidate_karya_cache(karya_id)
    return komentar

def add_rating(user: User, karya_id: int, nilai: int, ip_address: str = None) -> Rating:
    """
    Menambahkan atau mengupdate rating bintang pada karya.
    """
    karya = get_object_or_404(Karya, id=karya_id)
    
    if nilai < 1 or nilai > 5:
        raise ValidationError("Nilai rating harus berada di rentang 1 s.d. 5.")
        
    if user:
        # Jika terdaftar, gunakan mekanisme unique_together (update jika sudah ada)
        rating, created = Rating.objects.update_or_create(
            karya=karya,
            user=user,
            defaults={'nilai': nilai, 'ip_address': ip_address}
        )
    else:
        # Jika guest, cegah spam dengan membatasi IP address per karya (sederhana)
        if ip_address and Rating.objects.filter(karya=karya, ip_address=ip_address, user__isnull=True).exists():
            # Update rating dari IP yang sama
            rating = Rating.objects.filter(karya=karya, ip_address=ip_address, user__isnull=True).first()
            rating.nilai = nilai
            rating.save()
        else:
            rating = Rating.objects.create(
                karya=karya,
                nilai=nilai,
                ip_address=ip_address
            )
            
    invalidate_karya_cache(karya_id)
    return rating


# --- SERVICES ADMIN MODERASI ---

def moderasi_karya(admin_user: User, karya_id: int, status: str) -> Karya:
    """
    Melakukan persetujuan (moderasi) karya oleh Admin.
    """
    if admin_user.role != User.Role.ADMIN:
        raise PermissionDenied("Hanya Admin yang memiliki hak moderasi.")
        
    karya = get_object_or_404(Karya, id=karya_id)
    if status not in [Karya.StatusModerasi.PUBLISHED, Karya.StatusModerasi.REJECTED, Karya.StatusModerasi.DRAFT]:
        raise ValidationError("Status moderasi tidak valid.")
        
    karya.status_moderasi = status
    karya.save()
    
    invalidate_karya_cache(karya_id)
    return karya
