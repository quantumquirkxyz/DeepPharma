from sqlalchemy.orm import Session

from ...models import Usuario


class SqlAlchemyUserRepository:
    """Persistence adapter for active authentication users."""

    def __init__(self, db: Session):
        self.db = db

    def find_active_by_username(self, username: str) -> Usuario | None:
        return (
            self.db.query(Usuario)
            .filter_by(username=username, activo=True)
            .one_or_none()
        )
