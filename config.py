
import os

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "library.db"
)

APP_NAME = "Library Management System"

# Fine charged per overdue day (₹)
FINE_PER_DAY = 5

# Maximum active books per student
MAX_BORROW_BOOKS = 3

# Number of days a student can borrow a book
BORROW_DURATION_DAYS = 14
