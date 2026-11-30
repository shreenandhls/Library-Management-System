from database.initialize import initialize_database
from ui.login import create_login_window


def main():

    initialize_database()

    print("Database initialized successfully!")

    create_login_window()


if __name__ == "__main__":
    main()