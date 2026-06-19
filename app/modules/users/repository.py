"""User persistence. Pure data access over an injected session."""

from sqlalchemy.orm import Session

from app.modules.users.models import User


class UserRepository:
    """All DB access for users goes through here; takes a session, never makes one."""

    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.session.query(User).filter(User.email == email).first()

    def list(self) -> list[User]:
        return self.session.query(User).all()

    def create(self, email: str, name: str) -> User:
        user = User(email=email, name=name)
        self.session.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user
