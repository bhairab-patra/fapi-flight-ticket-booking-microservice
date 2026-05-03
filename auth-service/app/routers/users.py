from fastapi import APIRouter, Depends
from ..schemas.user import UserResponse, UserUpdate
from ..services.user_service import UserService
from ..dependencies import get_user_service, get_current_user_id, require_admin

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/me", response_model=UserResponse)
async def get_me(
    user_id: int = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service),
):
    return await service.get_by_id(user_id)


@router.put("/me", response_model=UserResponse)
async def update_me(
    req: UserUpdate,
    user_id: int = Depends(get_current_user_id),
    service: UserService = Depends(get_user_service),
):
    return await service.update(user_id, req)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    _: str = Depends(require_admin),
    service: UserService = Depends(get_user_service),
):
    return await service.get_by_id(user_id)


@router.get("/", response_model=list[UserResponse])
async def list_users(
    _: str = Depends(require_admin),
    service: UserService = Depends(get_user_service),
):
    return await service.get_all()


@router.delete("/{user_id}", status_code=204)
async def deactivate_user(
    user_id: int,
    _: str = Depends(require_admin),
    service: UserService = Depends(get_user_service),
):
    await service.deactivate(user_id)
