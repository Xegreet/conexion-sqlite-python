from contextlib import closing
from io import BytesIO
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from conectar_sqlite import SAMPLE, URL, download_and_query, get_people


class PeopleTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "test #1.sqlite3"
        with closing(sqlite3.connect(self.db)) as connection:
            connection.executescript("""
                CREATE TABLE personas (id INTEGER, nombre TEXT, correo TEXT);
                INSERT INTO personas VALUES (2, 'José', 'j@example.com');
                INSERT INTO personas VALUES (0, 'Sara', 's@example.com');
            """)

    def test_rows_sorted_by_id(self):
        self.assertEqual([row[0] for row in get_people(self.db)], [0, 2])

    def test_zero_is_a_valid_filter(self):
        self.assertEqual(get_people(self.db, 0), [(0, "Sara", "s@example.com")])

    def test_unknown_id(self):
        self.assertEqual(get_people(self.db, 5), [])

    def test_missing_file_is_not_created(self):
        missing = self.db.with_name("missing.db")
        with self.assertRaises(sqlite3.OperationalError):
            get_people(missing)
        self.assertFalse(missing.exists())

    def test_wrong_schema(self):
        with closing(sqlite3.connect(self.db)) as connection:
            connection.execute("DROP TABLE personas")
        with self.assertRaises(sqlite3.OperationalError):
            get_people(self.db)

    def test_bundled_sample(self):
        self.assertEqual([row[0] for row in get_people(SAMPLE)], [1, 2])

    @patch("conectar_sqlite.urlopen")
    def test_optional_download(self, request):
        request.return_value = BytesIO(self.db.read_bytes())
        self.assertEqual(download_and_query(2), [(2, "José", "j@example.com")])
        request.assert_called_once_with(URL, timeout=10)
