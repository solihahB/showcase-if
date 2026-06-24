from django.core.cache import cache
from django.db.models import Avg, Q
from django.shortcuts import get_object_or_404
from showcase.models import Karya, Prestasi, Kategori

def get_kategori_list() -> list:
    """
    Mengambil daftar kategori. Di-cache di Redis.
    """
    cache_key = "showcase:kategori:list"
    data = cache.get(cache_key)
    if data is not None:
        return data
        
    categories = Kategori.objects.all()
    serialized = [
        {
            "id": cat.id,
            "nama": cat.nama,
            "slug": cat.slug
        } for cat in categories
    ]
    cache.set(cache_key, serialized, timeout=86400) # Cache selama 24 jam
    return serialized

def get_karya_list(role_filter: str = None, kategori_id: int = None, search_query: str = None) -> list:
    """
    Mengambil daftar karya publik dengan filter. Di-cache di Redis menggunakan Cache-Aside.
    """
    # Buat cache key dinamis berdasarkan filter
    cache_key = f"showcase:karya:list:{role_filter}:{kategori_id}:{search_query}"
    data = cache.get(cache_key)
    if data is not None:
        return data
        
    # Query Database
    qs = Karya.objects.filter(status_moderasi=Karya.StatusModerasi.PUBLISHED)
    
    if role_filter:
        qs = qs.filter(user__role=role_filter)
    if kategori_id:
        qs = qs.filter(kategori_id=kategori_id)
    if search_query:
        search_query = search_query.strip()
        qs = qs.filter(
            Q(judul__icontains=search_query) | 
            Q(deskripsi__icontains=search_query) |
            Q(user__first_name__icontains=search_query) |
            Q(user__last_name__icontains=search_query)
        )
        
    # Anotasi rating rata-rata
    qs = qs.select_related('user', 'kategori').annotate(avg_rating=Avg('rating_list__nilai'))
    
    serialized = []
    for item in qs:
        serialized.append({
            "id": item.id,
            "judul": item.judul,
            "kategori": {
                "id": item.kategori.id,
                "nama": item.kategori.nama,
                "slug": item.kategori.slug,
            },
            "user": {
                "id": item.user.id,
                "email": item.user.email,
                "first_name": item.user.first_name,
                "last_name": item.user.last_name,
                "role": item.user.role,
                "nim_nip": item.user.nim_nip,
                "avatar": item.user.avatar.url if item.user.avatar else None,
            },
            "thumbnail": item.thumbnail.url if item.thumbnail else None,
            "status_moderasi": item.status_moderasi,
            "created_at": item.created_at,
            "avg_rating": item.avg_rating or 0.0
        })
        
    cache.set(cache_key, serialized, timeout=3600) # Cache selama 1 jam
    return serialized

def get_karya_detail(karya_id: int) -> dict:
    """
    Mengambil detail karya lengkap dengan komentar & rating. Di-cache di Redis.
    """
    cache_key = f"showcase:karya:detail:{karya_id}"
    data = cache.get(cache_key)
    if data is not None:
        return data
        
    # Ambil data dari database jika cache miss
    item = get_object_or_404(
        Karya.objects.select_related('user', 'kategori').prefetch_related(
            'anggota_tim', 
            'komentar_list__user', 
            'rating_list__user'
        ), 
        id=karya_id
    )
    
    # Hitung avg rating
    avg_rating = item.rating_list.aggregate(avg=Avg('nilai'))['avg'] or 0.0
    
    serialized = {
        "id": item.id,
        "judul": item.judul,
        "deskripsi": item.deskripsi,
        "kategori": {
            "id": item.kategori.id,
            "nama": item.kategori.nama,
            "slug": item.kategori.slug,
        },
        "user": {
            "id": item.user.id,
            "email": item.user.email,
            "first_name": item.user.first_name,
            "last_name": item.user.last_name,
            "role": item.user.role,
            "nim_nip": item.user.nim_nip,
            "avatar": item.user.avatar.url if item.user.avatar else None,
        },
        "thumbnail": item.thumbnail.url if item.thumbnail else None,
        "media_file": item.media_file.url if item.media_file else None,
        "link_demo": item.link_demo,
        "link_github": item.link_github,
        "dosen_pembimbing": item.dosen_pembimbing,
        "status_moderasi": item.status_moderasi,
        "created_at": item.created_at,
        "updated_at": item.updated_at,
        "avg_rating": avg_rating,
        "anggota_tim": [
            {
                "id": a.id,
                "email": a.email,
                "first_name": a.first_name,
                "last_name": a.last_name,
                "role": a.role,
                "nim_nip": a.nim_nip,
                "avatar": a.avatar.url if a.avatar else None,
            } for a in item.anggota_tim.all()
        ],
        "komentar_list": [
            {
                "id": k.id,
                "guest_name": k.guest_name,
                "content": k.content,
                "created_at": k.created_at,
                "user": {
                    "id": k.user.id,
                    "email": k.user.email,
                    "first_name": k.user.first_name,
                    "last_name": k.user.last_name,
                    "role": k.user.role,
                    "nim_nip": k.user.nim_nip,
                    "avatar": k.user.avatar.url if k.user.avatar else None,
                } if k.user else None
            } for k in item.komentar_list.all()
        ],
        "rating_list": [
            {
                "id": r.id,
                "nilai": r.nilai,
                "user": {
                    "id": r.user.id,
                    "email": r.user.email,
                    "first_name": r.user.first_name,
                    "last_name": r.user.last_name,
                    "role": r.user.role,
                    "nim_nip": r.user.nim_nip,
                    "avatar": r.user.avatar.url if r.user.avatar else None,
                } if r.user else None
            } for r in item.rating_list.all()
        ]
    }
    
    cache.set(cache_key, serialized, timeout=3600)
    return serialized

def get_prestasi_list(tingkat_filter: str = None, tahun_filter: int = None) -> list:
    """
    Mengambil daftar prestasi publik dengan filter. Di-cache di Redis.
    """
    cache_key = f"showcase:prestasi:list:{tingkat_filter}:{tahun_filter}"
    data = cache.get(cache_key)
    if data is not None:
        return data
        
    qs = Prestasi.objects.select_related('user')
    if tingkat_filter:
        qs = qs.filter(tingkat=tingkat_filter)
    if tahun_filter:
        qs = qs.filter(tahun=tahun_filter)
        
    serialized = []
    for item in qs:
        serialized.append({
            "id": item.id,
            "judul": item.judul,
            "deskripsi": item.deskripsi,
            "tingkat": item.tingkat,
            "tahun": item.tahun,
            "sertifikat": item.sertifikat.url if item.sertifikat else None,
            "created_at": item.created_at,
            "user": {
                "id": item.user.id,
                "email": item.user.email,
                "first_name": item.user.first_name,
                "last_name": item.user.last_name,
                "role": item.user.role,
                "nim_nip": item.user.nim_nip,
                "avatar": item.user.avatar.url if item.user.avatar else None,
            }
        })
        
    cache.set(cache_key, serialized, timeout=3600)
    return serialized
