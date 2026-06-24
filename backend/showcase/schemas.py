from ninja import Schema
from typing import List, Optional
from datetime import datetime

class KategoriOut(Schema):
    id: int
    nama: str
    slug: str

class UserSimpleOut(Schema):
    id: int
    email: str
    first_name: str
    last_name: str
    role: str
    nim_nip: str
    avatar: Optional[str] = None

class KomentarOut(Schema):
    id: int
    user: Optional[UserSimpleOut] = None
    guest_name: Optional[str] = None
    content: str
    created_at: datetime

class RatingOut(Schema):
    id: int
    nilai: int
    user: Optional[UserSimpleOut] = None

class KaryaListOut(Schema):
    id: int
    judul: str
    kategori: KategoriOut
    user: UserSimpleOut
    thumbnail: Optional[str] = None
    status_moderasi: str
    created_at: datetime
    avg_rating: Optional[float] = 0.0

class KaryaDetailOut(Schema):
    id: int
    judul: str
    deskripsi: str
    kategori: KategoriOut
    user: UserSimpleOut
    thumbnail: Optional[str] = None
    media_file: Optional[str] = None
    link_demo: Optional[str] = None
    link_github: Optional[str] = None
    dosen_pembimbing: str
    status_moderasi: str
    created_at: datetime
    updated_at: datetime
    anggota_tim: List[UserSimpleOut]
    komentar_list: List[KomentarOut]
    rating_list: List[RatingOut]
    avg_rating: Optional[float] = 0.0

class PrestasiOut(Schema):
    id: int
    user: UserSimpleOut
    judul: str
    deskripsi: str
    tingkat: str
    tahun: int
    sertifikat: Optional[str] = None
    created_at: datetime

class KaryaCreateIn(Schema):
    judul: str
    deskripsi: str
    kategori_nama: str
    link_demo: Optional[str] = ""
    link_github: Optional[str] = ""
    dosen_pembimbing: Optional[str] = ""
    anggota_tim_ids: Optional[List[int]] = []

class PrestasiCreateIn(Schema):
    judul: str
    deskripsi: str
    tingkat: str
    tahun: int

class KomentarIn(Schema):
    content: str
    guest_name: Optional[str] = None # Diisi jika guest

class RatingIn(Schema):
    nilai: int
