from fastapi import HTTPException, status
from ..models.user import User
from ..repositories.user_repository import UserRepository
from ..schemas.user import UserUpdate


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    async def get_by_id(self, user_id: int) -> User:
        user = await self.repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        return user

    async def update(self, user_id: int, req: UserUpdate) -> User:
        user = await self.get_by_id(user_id)
        if req.first_name is not None:
            user.first_name = req.first_name
        if req.last_name is not None:
            user.last_name = req.last_name
        if req.phone is not None:
            user.phone = req.phone
        return await self.repo.update(user)

    async def deactivate(self, user_id: int) -> None:
        user = await self.get_by_id(user_id)
        user.is_active = False
        await self.repo.update(user)

    async def get_all(self) -> list[User]:
        return await self.repo.get_all()
