import pytest


@pytest.fixture(autouse=True)
def reset_database() -> None:
    from test_health import engine

    with engine.begin() as connection:
        from app.database import Base

        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
