"""Reads the app's PostgreSQL database. The connection is read-only: tests change data through the app, never here."""
import psycopg
from psycopg.rows import dict_row

from utils import config


class Database:
    def __init__(self):
        try:
            self._connection = psycopg.connect(
                host=config.DB_HOST, port=config.DB_PORT, dbname=config.DB_NAME, user=config.DB_USER,
                password=config.DB_PASSWORD.reveal(), connect_timeout=10, row_factory=dict_row,
                # Each query stands alone. An open transaction would block the data reset.
                autocommit=True, options="-c default_transaction_read_only=on",
            )
        except psycopg.OperationalError as e:
            raise RuntimeError(
                f"Could not open the database at {config.DB_HOST}:{config.DB_PORT}. Is the app running, and is "
                f"DB_PASSWORD in .env the same as in the app's .env? ({e})"
            ) from None

    def rows(self, sql: str, **values) -> list[dict]:
        """rows("select * from loans where id = %(loan)s", loan=...) — always pass values this way."""
        return self._connection.execute(sql, values).fetchall()

    def row(self, sql: str, **values) -> dict:
        """The only row. Fails if there is none, or more than one."""
        found = self.rows(sql, **values)
        assert len(found) == 1, f"Expected 1 row, found {len(found)}: {sql}"
        return found[0]

    def close(self) -> None:
        self._connection.close()
