from fastapi import APIRouter, Depends

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserRead, UserUpdate

from app.dependencies.get_session import get_session
from app.dependencies.get_current_user import get_current_user

from app.interactors.user.update_current_user import UpdateCurrentUser
from app.interactors.user.delete_current_user import DeleteCurrentUser

router = APIRouter(prefix="/user", tags=["user"])


@router.get("", response_model=UserRead, status_code=200)
async def get_current_user(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("", response_model=UserRead, status_code=200)
async def update_current_user(
    user: UserUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    return await UpdateCurrentUser.call(user, session, current_user)


@router.delete("", status_code=200)
async def delete_current_user(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    await DeleteCurrentUser.call(current_user, session)
