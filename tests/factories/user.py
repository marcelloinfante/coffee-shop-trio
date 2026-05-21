from pydantic import EmailStr, Field
from sqlmodel.ext.asyncio.session import AsyncSession

from faker import Faker

from app.models.user import User, RoleEnum

from app.utils.encrypt_password import encrypt_password

from tests.factories.base import BaseFactory

fake = Faker()


class UserFactory(BaseFactory):
    role: RoleEnum | None = RoleEnum.CUSTOMER

    email: EmailStr | None = Field(default_factory=fake.unique.email)
    password: str | None = Field(default_factory=fake.password)
    last_name: str | None = Field(default_factory=fake.unique.last_name)
    first_name: str | None = Field(default_factory=fake.unique.first_name)

    def new(self) -> User:
        hashed_password = encrypt_password(self.password) if self.password else None

        user_data = self.model_dump(exclude={"password"})
        user_data.update({"hashed_password": hashed_password})

        return User.model_validate(user_data)

    async def create(self, session: AsyncSession) -> User:
        user = self.new()

        session.add(user)
        await session.commit()
        await session.refresh(user)

        return user
