import pytest

from sqlmodel.ext.asyncio.session import AsyncSession
from app.dependencies.get_session import get_session

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_get_session():
    """Test that get_session returns an AsyncSession instance."""
    session_generator = get_session()
    session = await anext(session_generator)

    assert isinstance(session, AsyncSession)
    assert session.is_active


@pytest.mark.asyncio
async def test_get_session_multiple_calls_create_separate_sessions():
    """Test that multiple calls to get_session create independent sessions."""
    session_generator_1 = get_session()
    session_1 = await anext(session_generator_1)

    session_generator_2 = get_session()
    session_2 = await anext(session_generator_2)

    # Should be different session objects
    assert session_1 is not session_2
    assert id(session_1) != id(session_2)

    # Both should be active
    assert session_1.is_active
    assert session_2.is_active
