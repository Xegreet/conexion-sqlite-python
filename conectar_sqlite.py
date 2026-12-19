"""Query a local copy of the sample contacts database."""

import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from urllib.request import urlopen

SAMPLE = Path(__file__).with_name("datos.sqlite3")
URL = "https://raw.githubusercontent.com/Xegreet/conexion-sqlite-python/main/datos.sqlite3"


def get_people(database: Path, person_id: int | None = None) -> list[tuple[int, str, str]]:
    """Read matching rows in ID order and close the connection on every path."""
    query = "SELECT id, nombre, correo FROM personas"
    params = ()
    if person_id is not None:
        query += " WHERE id = ?"
        params = (person_id,)

    uri = database.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        return connection.execute(query + " ORDER BY id", params).fetchall()


def download_and_query(person_id: int | None) -> list[tuple[int, str, str]]:
    """Use a temporary copy so a download never overwrites the local database."""
    with TemporaryDirectory() as folder:
        database = Path(folder) / "datos.sqlite3"
        with urlopen(URL, timeout=10) as response:
            database.write_bytes(response.read())
        return get_people(database, person_id)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", type=int, help="Show one person by ID")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--database", type=Path, default=SAMPLE, help="Path to a SQLite file")
    source.add_argument("--download", action="store_true", help="Use the sample from GitHub")
    args = parser.parse_args()
    try:
        if args.download:
            rows = download_and_query(args.id)
        else:
            rows = get_people(args.database, args.id)
    except (OSError, sqlite3.Error, OverflowError, ValueError) as error:
        parser.error(str(error))

    if not rows:
        print("No matching records.")
    for person_id, name, email in rows:
        print(f"{person_id} | {name} | {email}")


if __name__ == "__main__":
    main()
