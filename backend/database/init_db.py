from sqlalchemy import inspect

from backend.database.connection import Base, engine
from backend.database.models import EnquiryRecord, LeadRecord


def initialize_database() -> None:
    Base.metadata.create_all(
        bind=engine,
        tables=[
            EnquiryRecord.__table__,
            LeadRecord.__table__,
        ],
    )

    inspector = inspect(engine)

    print("Database initialized successfully!")
    print("Available tables:")

    for table_name in inspector.get_table_names():
        print(f" - {table_name}")


if __name__ == "__main__":
    initialize_database()
