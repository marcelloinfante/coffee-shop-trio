import os
import sys
import asyncio

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from sqlmodel.ext.asyncio.session import AsyncSession

from app.db import engine

from tests.factories.user import UserFactory


async def seed():
    async with AsyncSession(engine) as session:
        await UserFactory(
            email="test@test.com", password="test123", is_admin=True
        ).create(session=session)


asyncio.run(seed())
