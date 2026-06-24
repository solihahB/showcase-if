from typing import List
from ninja import Router
from django.core.exceptions import ValidationError
from ninja.errors import HttpError
from django.conf import settings
import jwt

from users.models import User
from users.schemas import RegisterIn, LoginIn, TokenOut, UserOut, MessageOut
from users import services
from ninja.security import HttpBearer

# Auth Middleware menggunakan JWT kustom
class JWTAuth(HttpBearer):
    def authenticate(self, request, token):
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            user_id = payload.get('user_id')
            user = User.objects.get(id=user_id)
            
            # Pasang user ke request agar bisa diakses di handler/service
            request.user = user
            request.auth_role = payload.get('role')
            return user
        except (jwt.ExpiredSignatureError, jwt.InvalidTokenError, User.DoesNotExist):
            return None

router = Router()
auth_router = Router() # Untuk router yang diproteksi

@router.post("/register", response={201: MessageOut, 400: MessageOut})
def register(request, data: RegisterIn):
    try:
        services.register_user(data.dict())
        return 201, {"message": "Registrasi berhasil. Silakan login."}
    except ValidationError as e:
        return 400, {"message": str(e.message) if hasattr(e, 'message') else str(e)}

@router.post("/login", response={200: TokenOut, 400: MessageOut})
def login(request, data: LoginIn):
    try:
        tokens = services.login_user(data.dict())
        return 200, tokens
    except ValidationError as e:
        return 400, {"message": str(e.message) if hasattr(e, 'message') else str(e)}

# Route yang membutuhkan login
@router.get("/me", auth=JWTAuth(), response={200: UserOut, 401: MessageOut})
def get_profile(request):
    user = request.user
    # Kembalikan detail profil user
    return 200, {
        "id": user.id,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "role": user.role,
        "nim_nip": user.nim_nip,
        "bio": user.bio,
        "linkedin_url": user.linkedin_url,
        "github_url": user.github_url,
        "avatar": user.avatar.url if user.avatar else None
    }

@router.get("/users", auth=JWTAuth(), response={200: List[UserOut], 403: MessageOut})
def list_users(request):
    users = User.objects.all()
    serialized = []
    for user in users:
        serialized.append({
            "id": user.id,
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role,
            "nim_nip": user.nim_nip,
            "bio": user.bio,
            "linkedin_url": user.linkedin_url,
            "github_url": user.github_url,
            "avatar": user.avatar.url if user.avatar else None
        })
    return 200, serialized
