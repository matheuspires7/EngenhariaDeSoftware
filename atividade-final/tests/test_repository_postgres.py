import os
from datetime import date
from decimal import Decimal

import psycopg
import pytest

from src.ledger import AccountLedger, LimiteMensalExcedidoError
from src.repository import PostgresEntryRepository
from src.strategies import TieredCashbackStrategy

DATABASE_URL = os.environ.get("DATABASE_URL")

pytestmark = pytest.mark.skipif(
    not DATABASE_URL, reason="defina DATABASE_URL para rodar com o PostgreSQL")


@pytest.fixture
def repo():
    repositorio = PostgresEntryRepository(DATABASE_URL)
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute("TRUNCATE lancamentos RESTART IDENTITY")
    return repositorio


def test_salva_e_le_do_banco(repo):
    ledger = AccountLedger(estrategia=TieredCashbackStrategy(), repositorio=repo)
    ledger.registrar_despesa("150", "mercado", date(2026, 12, 1))
    [entry] = repo.listar()
    assert entry.valor == Decimal("150.00")
    assert entry.beneficio == Decimal("3.00")


def test_total_do_mes_vem_do_banco(repo):
    ledger = AccountLedger(repositorio=repo)
    ledger.registrar_despesa("100", "novembro", date(2026, 11, 30))
    ledger.registrar_despesa("40", "dezembro", date(2026, 12, 1))
    assert repo.total_do_mes(2026, 12) == Decimal("40.00")


def test_despesa_recusada_nao_vai_para_o_banco(repo):
    ledger = AccountLedger(limite_mensal="100", repositorio=repo)
    ledger.registrar_despesa("80", "mercado", date(2026, 12, 1))
    with pytest.raises(LimiteMensalExcedidoError):
        ledger.registrar_despesa("30", "cinema", date(2026, 12, 2))
    assert len(repo.listar()) == 1


def test_estorno_remove_do_banco(repo):
    ledger = AccountLedger(repositorio=repo)
    entry = ledger.registrar_despesa("60", "cinema", date(2026, 12, 1))
    ledger.estornar(entry)
    assert repo.listar() == []
