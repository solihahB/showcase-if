from typing import List, Optional
from ninja import Router, Form, File
from ninja.files import UploadedFile
from ninja.errors import HttpError
from django.core.exceptions import ValidationError, PermissionDenied
from django.shortcuts import get_object_or_404
from django.http import HttpRequest

from users.routers import JWTAuth
from users.schemas import MessageOut
from showcase.schemas import (
    KategoriOut, KaryaListOut, KaryaDetailOut, PrestasiOut,
    KaryaCreateIn, PrestasiCreateIn, KomentarIn, KomentarOut, RatingIn, RatingOut
)
from showcase import selectors, services
from showcase.models import Karya

# Helper untuk Autentikasi Opsional (misal pada rating/komentar publik)
def get_optional_user(request: HttpRequest):
    auth_header = request.headers.get('Authorization')
    if auth_header and auth_header.startswith('Bearer '):
        token = auth_header.split(' ')[1]
        jwt_auth = JWTAuth()
        return jwt_auth.authenticate(request, token)
    return None

router = Router()

# --- ENDPOINTS PUBLIK (CACHE-ASIDE REDIS) ---

@router.get("/kategori", response=List[KategoriOut])
def list_kategori(request):
    return selectors.get_kategori_list()

@router.get("/karya", response=List[KaryaListOut])
def list_karya(
    request, 
    role: Optional[str] = None, 
    kategori_id: Optional[int] = None, 
    search: Optional[str] = None
):
    return selectors.get_karya_list(role_filter=role, kategori_id=kategori_id, search_query=search)

@router.get("/karya/{karya_id}", response=KaryaDetailOut)
def detail_karya(request, karya_id: int):
    return selectors.get_karya_detail(karya_id)

@router.get("/prestasi", response=List[PrestasiOut])
def list_prestasi(request, tingkat: Optional[str] = None, tahun: Optional[int] = None):
    return selectors.get_prestasi_list(tingkat_filter=tingkat, tahun_filter=tahun)


# --- ENDPOINTS INTERAKSI (KOMENTAR & RATING) ---

@router.post("/karya/{karya_id}/komentar", response={201: KomentarOut, 400: MessageOut})
def add_komentar(request, karya_id: int, data: KomentarIn):
    try:
        # Cek apakah pengirim login
        user = get_optional_user(request)
        komentar = services.add_komentar(
            user=user,
            karya_id=karya_id,
            content=data.content,
            guest_name=data.guest_name
        )
        
        # Serialize hasil komentar
        return 201, {
            "id": komentar.id,
            "content": komentar.content,
            "guest_name": komentar.guest_name,
            "created_at": komentar.created_at,
            "user": {
                "id": komentar.user.id,
                "email": komentar.user.email,
                "first_name": komentar.user.first_name,
                "last_name": komentar.user.last_name,
                "role": komentar.user.role,
                "nim_nip": komentar.user.nim_nip,
                "avatar": komentar.user.avatar.url if komentar.user.avatar else None,
            } if komentar.user else None
        }
    except (ValidationError, HttpError) as e:
        return 400, {"message": str(e)}

@router.post("/karya/{karya_id}/rating", response={200: RatingOut, 400: MessageOut})
def add_rating(request, karya_id: int, data: RatingIn):
    try:
        user = get_optional_user(request)
        
        # Ambil IP address pengakses
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
            
        rating = services.add_rating(
            user=user,
            karya_id=karya_id,
            nilai=data.nilai,
            ip_address=ip
        )
        return 200, {
            "id": rating.id,
            "nilai": rating.nilai,
            "user": {
                "id": rating.user.id,
                "email": rating.user.email,
                "first_name": rating.user.first_name,
                "last_name": rating.user.last_name,
                "role": rating.user.role,
                "nim_nip": rating.user.nim_nip,
                "avatar": rating.user.avatar.url if rating.user.avatar else None,
            } if rating.user else None
        }
    except ValidationError as e:
        return 400, {"message": str(e.message) if hasattr(e, 'message') else str(e)}


# --- ENDPOINTS KONTRIBUTOR (JWT PROTECTED) ---

@router.post("/karya", auth=JWTAuth(), response={201: KaryaDetailOut, 400: MessageOut})
def create_karya_endpoint(
    request, 
    data: Form[KaryaCreateIn], 
    thumbnail: UploadedFile = File(...), 
    media: Optional[UploadedFile] = File(None)
):
    try:
        karya = services.create_karya(
            user=request.user,
            data=data.dict(),
            thumbnail_file=thumbnail,
            media_file=media
        )
        # Ambil detail ter-cache
        return 201, selectors.get_karya_detail(karya.id)
    except ValidationError as e:
        return 400, {"message": str(e)}

@router.post("/karya/{karya_id}/update", auth=JWTAuth(), response={200: KaryaDetailOut, 400: MessageOut, 403: MessageOut})
def update_karya_endpoint(
    request, 
    karya_id: int, 
    data: Form[KaryaCreateIn], 
    thumbnail: Optional[UploadedFile] = File(None), 
    media: Optional[UploadedFile] = File(None)
):
    try:
        # Konversi fields kosong dari Form data
        clean_data = {k: v for k, v in data.dict().items() if v is not None and v != ""}
        karya = services.update_karya(
            user=request.user,
            karya_id=karya_id,
            data=clean_data,
            thumbnail_file=thumbnail,
            media_file=media
        )
        return 200, selectors.get_karya_detail(karya.id)
    except PermissionDenied as e:
        return 403, {"message": str(e)}
    except ValidationError as e:
        return 400, {"message": str(e)}

@router.delete("/karya/{karya_id}", auth=JWTAuth(), response={200: MessageOut, 403: MessageOut})
def delete_karya_endpoint(request, karya_id: int):
    try:
        services.delete_karya(user=request.user, karya_id=karya_id)
        return 200, {"message": "Karya berhasil dihapus."}
    except PermissionDenied as e:
        return 403, {"message": str(e)}

@router.post("/prestasi", auth=JWTAuth(), response={201: PrestasiOut, 400: MessageOut})
def create_prestasi_endpoint(
    request, 
    data: Form[PrestasiCreateIn], 
    sertifikat: Optional[UploadedFile] = File(None)
):
    try:
        prestasi = services.create_prestasi(
            user=request.user,
            data=data.dict(),
            sertifikat_file=sertifikat
        )
        # Ambil list prestasi agar cache key list ter-refresh secara internal
        selectors.get_prestasi_list()
        return 201, {
            "id": prestasi.id,
            "judul": prestasi.judul,
            "deskripsi": prestasi.deskripsi,
            "tingkat": prestasi.tingkat,
            "tahun": prestasi.tahun,
            "sertifikat": prestasi.sertifikat.url if prestasi.sertifikat else None,
            "created_at": prestasi.created_at,
            "user": {
                "id": prestasi.user.id,
                "email": prestasi.user.email,
                "first_name": prestasi.user.first_name,
                "last_name": prestasi.user.last_name,
                "role": prestasi.user.role,
                "nim_nip": prestasi.user.nim_nip,
                "avatar": prestasi.user.avatar.url if prestasi.user.avatar else None,
            }
        }
    except ValidationError as e:
        return 400, {"message": str(e)}


# --- ENDPOINTS ADMIN ONLY (MODERASI & DATA ENTRY SENTRAL) ---

@router.post("/admin/karya/{karya_id}/moderasi", auth=JWTAuth(), response={200: MessageOut, 403: MessageOut})
def moderasi_karya_endpoint(request, karya_id: int, status: str):
    try:
        services.moderasi_karya(admin_user=request.user, karya_id=karya_id, status=status)
        return 200, {"message": f"Karya berhasil di-moderasi dengan status: {status}"}
    except PermissionDenied as e:
        return 403, {"message": str(e)}
    except ValidationError as e:
        return 400, {"message": str(e)}

@router.post("/admin/karya/create-as-admin", auth=JWTAuth(), response={201: KaryaDetailOut, 400: MessageOut, 403: MessageOut})
def create_karya_as_admin_endpoint(
    request, 
    target_user_id: int, 
    data: Form[KaryaCreateIn], 
    thumbnail: UploadedFile = File(...), 
    media: Optional[UploadedFile] = File(None)
):
    try:
        karya = services.create_karya_as_admin(
            admin_user=request.user,
            target_user_id=target_user_id,
            data=data.dict(),
            thumbnail_file=thumbnail,
            media_file=media
        )
        return 201, selectors.get_karya_detail(karya.id)
    except PermissionDenied as e:
        return 403, {"message": str(e)}
    except ValidationError as e:
        return 400, {"message": str(e)}

@router.post("/admin/prestasi/create-as-admin", auth=JWTAuth(), response={201: PrestasiOut, 400: MessageOut, 403: MessageOut})
def create_prestasi_as_admin_endpoint(
    request, 
    target_user_id: int, 
    data: Form[PrestasiCreateIn], 
    sertifikat: Optional[UploadedFile] = File(None)
):
    try:
        prestasi = services.create_prestasi_as_admin(
            admin_user=request.user,
            target_user_id=target_user_id,
            data=data.dict(),
            sertifikat_file=sertifikat
        )
        return 201, {
            "id": prestasi.id,
            "judul": prestasi.judul,
            "deskripsi": prestasi.deskripsi,
            "tingkat": prestasi.tingkat,
            "tahun": prestasi.tahun,
            "sertifikat": prestasi.sertifikat.url if prestasi.sertifikat else None,
            "created_at": prestasi.created_at,
            "user": {
                "id": prestasi.user.id,
                "email": prestasi.user.email,
                "first_name": prestasi.user.first_name,
                "last_name": prestasi.user.last_name,
                "role": prestasi.user.role,
                "nim_nip": prestasi.user.nim_nip,
                "avatar": prestasi.user.avatar.url if prestasi.user.avatar else None,
            }
        }
    except PermissionDenied as e:
        return 403, {"message": str(e)}
    except ValidationError as e:
        return 400, {"message": str(e)}
