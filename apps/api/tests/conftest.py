import pytest


@pytest.fixture(autouse=True)
def reset_database() -> None:
    from test_health import engine

    from app.database import Base

    # Collection order can register models after the shared engine is built.
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        for table in reversed(Base.metadata.sorted_tables):
            connection.execute(table.delete())
