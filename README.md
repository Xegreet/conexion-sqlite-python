# Query SQLite with Python

Look up a contact by ID or list the complete sample in order. The default command reads the [bundled database](datos.sqlite3) offline. Python 3.10+ is the only requirement.

## Try it

```bash
git clone https://github.com/Xegreet/conexion-sqlite-python.git
cd conexion-sqlite-python
python conectar_sqlite.py
python conectar_sqlite.py --id 1
python conectar_sqlite.py --id 999
```

The sample contains two rows, with IDs 1 and 2. The second query returns one row in `id | nombre | correo` format. The last query prints `No matching records.`

## How the lookup works

[The Python script](conectar_sqlite.py) binds the ID separately from the query. With a filter, SQLite runs the following statement.

```sql
SELECT id, nombre, correo
FROM personas
WHERE id = ?
ORDER BY id;
```

Without a filter, the script omits the `WHERE` clause. It opens the file in read-only mode to avoid creating an empty database when a path is wrong. The connection closes even if a query fails.

| Option | Behavior |
| --- | --- |
| `--database sample.db` | Read another local file with the same table and columns. |
| `--download` | Download the GitHub sample to a temporary directory for this run. Requires internet access. |
| `--id 2` | Filter either source by integer ID. |

The script reads the result into memory, so this example is intended for small tables.

## Tests

```bash
python -m unittest -v
```

The [tests](test_conectar_sqlite.py) use temporary files, the bundled sample and a simulated download. They check ordering, a zero ID, missing records, missing files and an incompatible schema.
