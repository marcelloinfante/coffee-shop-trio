"""User profile management API endpoints.

Provides routes for viewing, updating, and deleting user profiles.
"""

from typing import Annotated

from fastapi import APIRouter, Body, Depends

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserRead, UserUpdate
from app.models.base import ValidationErrorResponse

from app.dependencies.get_session import get_session
from app.dependencies.get_current_user import GetCurrentUser

from app.interactors.user.update_current_user import UpdateCurrentUser
from app.interactors.user.delete_current_user import DeleteCurrentUser

router = APIRouter(prefix="/user", tags=["user"])


@router.get(
    "",
    response_model=UserRead,
    status_code=200,
    summary="Get the current user",
    description="Return the profile for the currently authenticated user.",
    response_description="Current user profile",
    responses={200: UserRead.openapi_response("Current user profile")},
)
async def get_current_user(current_user: User = Depends(GetCurrentUser())):
    """Get the currently authenticated user's profile information"""
    return current_user


@router.put(
    "",
    response_model=UserRead,
    status_code=200,
    summary="Update the current user",
    description="Apply a partial profile update to the currently authenticated user.",
    response_description="Updated user profile",
    responses={
        200: UserRead.openapi_response("Updated user profile"),
        422: ValidationErrorResponse.openapi_response("Invalid profile update payload"),
    },
)
async def update_current_user(
    user: Annotated[
        UserUpdate,
        Body(
            openapi_examples=UserUpdate.openapi_examples(
                summary="Profile update request"
            )
        ),
    ],
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser()),
):
    """Update the currently authenticated user's profile information"""
    return await UpdateCurrentUser.call(user, session, current_user)


@router.delete(
    "",
    status_code=200,
    summary="Delete the current user",
    description="Delete the currently authenticated user's account.",
    response_description="Successful deletion",
    responses={200: {"description": "Successful deletion"}},
)
async def delete_current_user(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser()),
):
    """Delete the currently authenticated user's account"""
    await DeleteCurrentUser.call(current_user, session)
