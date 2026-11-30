"""Starter tests for authentication helpers."""

import tempfile
import unittest
from pathlib import Path

from authentication.auth_service import authenticate, register_user
from authentication.password_utils import hash_password, verify_password
from database.connection import get_connection


class AuthTests(unittest.TestCase):
    def test_password_hash_verifies_only_matching_password(self) -> None:
        stored_hash = hash_password("example password")
        self.assertTrue(verify_password("example password", stored_hash))
        self.assertFalse(verify_password("wrong password", stored_hash))

    def test_user_can_register_and_authenticate(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            database_path = Path(temporary_directory) / "library.db"
            schema_path = Path(__file__).parents[1] / "database" / "schema.sql"
            with get_connection(database_path) as connection:
                connection.executescript(schema_path.read_text(encoding="utf-8"))
            register_user("reader", "secret", "student", database_path)
            user = authenticate("reader", "secret", database_path)
            self.assertIsNotNone(user)
            self.assertEqual(user["role"], "student")
            self.assertIsNone(authenticate("reader", "incorrect", database_path))


if __name__ == "__main__":
    unittest.main()
