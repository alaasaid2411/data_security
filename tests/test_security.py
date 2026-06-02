import tempfile
import unittest
from pathlib import Path

from src import database, migrate_db
from src.app import create_app


class SecurityTestCase(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test_users.db"
        database.DATABASE_PATH = self.db_path
        migrate_db.DATABASE_PATH = self.db_path

        self.app = create_app()
        self.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_valid_login_redirects_admin_to_dashboard(self):
        response = self.client.post(
            "/login",
            data={"username": "admin", "password": "admin123"},
            follow_redirects=False,
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin", response.headers["Location"])

    def test_invalid_login_does_not_authenticate(self):
        response = self.client.post(
            "/login",
            data={"username": "admin", "password": "wrong123"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid input or login failed.", response.data)

    def test_sql_injection_payloads_are_blocked_on_login(self):
        payloads = [
            ("admin' OR '1'='1", "anything"),
            ("' OR 1=1 --", "test"),
            ("admin'; DROP TABLE users; --", "test"),
        ]

        before_users = database.list_users()

        for username, password in payloads:
            response = self.client.post(
                "/login",
                data={"username": username, "password": password},
                follow_redirects=True,
            )

            self.assertEqual(response.status_code, 200)
            self.assertIn(b"Invalid input or login failed.", response.data)

            with self.client.session_transaction() as session:
                self.assertNotIn("username", session)
                self.assertNotIn("role", session)

        after_users = database.list_users()
        self.assertEqual(len(after_users), len(before_users))
        self.assertGreaterEqual(len(after_users), 10)

    def test_safe_demo_does_not_log_in_or_leak_tables(self):
        response = self.client.post(
            "/vulnerable-login",
            data={"username": "' OR 1=1 --", "password": "anything123"},
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Blocked suspicious SQL Injection input", response.data)
        self.assertNotIn(b"All Credit Cards Visible To Attacker", response.data)

        with self.client.session_transaction() as session:
            self.assertNotIn("username", session)
            self.assertNotIn("role", session)

    def test_register_rejects_malicious_username(self):
        response = self.client.post(
            "/register",
            data={
                "username": "admin' --",
                "password": "Safe1234",
                "first_name": "Test",
                "last_name": "User",
                "israeli_id": "123123123",
                "credit_card_number": "4111111111111111",
                "valid_date": "12/29",
                "cvc": "123",
            },
            follow_redirects=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"suspicious SQL", response.data)


if __name__ == "__main__":
    unittest.main()
