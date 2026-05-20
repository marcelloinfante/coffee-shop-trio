import pytest

from sqlmodel.ext.asyncio.session import AsyncSession
from app.dependencies.get_session import get_session


@pytest.mark.asyncio
async def test_get_session():
    session_generator = get_session()
    session = await anext(session_generator)

    assert isinstance(session, AsyncSession)
