from fastapi import APIRouter, Depends
from ..schemas.auth import RegisterRequest, LoginRequest, TokenResponse
from ..services.auth_service import AuthService
from ..dependencies import get_auth_service

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=201)
async def register(req: RegisterRequest, service: AuthService = Depends(get_auth_service)):
    """Register a new user and return JWT token."""
    return await service.register(req)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, service: AuthService = Depends(get_auth_service)):
    """Authenticate user and return JWT token."""
    return await service.login(req)
