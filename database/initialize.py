from database.connection import get_connection
from config import BASE_DIR
import os


def initialize_database():

    schema_path = os.path.join(
        BASE_DIR,
        "database",
        "schema.sql"
    )

    with open(schema_path, "r") as file:
        schema = file.read()

    connection = get_connection()

    try:
        connection.executescript(schema)
        connection.commit()

        print("Database initialized successfully!")

    finally:
        connection.close()