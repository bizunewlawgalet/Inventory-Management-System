from file_service import create_tables


def create_db():
    # Create JSON files used by the file service
    create_tables()


create_db()