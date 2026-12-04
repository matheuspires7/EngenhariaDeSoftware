import os
from abc import ABC, abstractmethod
from decimal import Decimal

import psycopg

from src.ledger import Entry


class EntryRepository(ABC):
    """Operações de dados que o AccountLedger usa."""

    @abstractmethod
    def adicionar(self, entry: Entry) -> None: ...

    @abstractmethod
    def remover(self, entry: Entry) -> bool: ...

    @abstractmethod
    def total_do_mes(self, ano: int, mes: int) -> Decimal: ...

    @abstractmethod
    def listar(self) -> list[Entry]: ...


class InMemoryEntryRepository(EntryRepository):
    def __init__(self):
        self._entries = []

    def adicionar(self, entry):
        self._entries.append(entry)

    def remover(self, entry):
        if entry in self._entries:
            self._entries.remove(entry)
            return True
        return False

    def total_do_mes(self, ano, mes):
        return sum((e.valor for e in self._entries
                    if e.data.year == ano and e.data.month == mes), Decimal("0"))

    def listar(self):
        return list(self._entries)


class PostgresEntryRepository(EntryRepository):
    def __init__(self, dsn=None):
        self._dsn = dsn or os.environ["DATABASE_URL"]
        self._criar_tabela()

    def _conectar(self):
        return psycopg.connect(self._dsn)

    def _criar_tabela(self):
        with self._conectar() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS lancamentos (
                    id         SERIAL PRIMARY KEY,
                    valor      NUMERIC(12, 2) NOT NULL CHECK (valor > 0),
                    descricao  TEXT NOT NULL,
                    data       DATE NOT NULL,
                    beneficio  NUMERIC(12, 2) NOT NULL DEFAULT 0
                )
            """)

    def adicionar(self, entry):
        with self._conectar() as conn:
            conn.execute(
                "INSERT INTO lancamentos (valor, descricao, data, beneficio) "
                "VALUES (%s, %s, %s, %s)",
                (entry.valor, entry.descricao, entry.data, entry.beneficio))

    def remover(self, entry):
        with self._conectar() as conn:
            cursor = conn.execute(
                "DELETE FROM lancamentos WHERE id = ("
                "  SELECT id FROM lancamentos"
                "  WHERE valor = %s AND descricao = %s AND data = %s"
                "  ORDER BY id DESC LIMIT 1)",
                (entry.valor, entry.descricao, entry.data))
            return cursor.rowcount == 1

    def total_do_mes(self, ano, mes):
        with self._conectar() as conn:
            (total,) = conn.execute(
                "SELECT COALESCE(SUM(valor), 0) FROM lancamentos "
                "WHERE EXTRACT(YEAR FROM data) = %s AND EXTRACT(MONTH FROM data) = %s",
                (ano, mes)).fetchone()
        return Decimal(total)

    def listar(self):
        with self._conectar() as conn:
            linhas = conn.execute(
                "SELECT valor, descricao, data, beneficio FROM lancamentos ORDER BY id"
            ).fetchall()
        return [Entry(v, d, dt, b) for v, d, dt, b in linhas]
