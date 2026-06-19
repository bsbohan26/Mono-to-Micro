"""User business logic. Sits between the router and the repository."""

import logging

from sqlalchemy.orm import Session

from app.modules.users.models import User
from app.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)


class UserService:
    def __init__(self, session: Session) -> None:
        self.repo = UserRepository(session)

    def get_user(self, user_id: int) -> User | None:
        return self.repo.get(user_id)

    def list_users(self) -> list[User]:
        return self.repo.list()

    def create_user(self, email: str, name: str) -> User:
        existing = self.repo.get_by_email(email)
        if existing:
            raise ValueError(f"User with email {email} already exists")
        user = self.repo.create(email=email, name=name)
        logger.info("Created user id=%s email=%s", user.id, user.email)
        return user
