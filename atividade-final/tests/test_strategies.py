from datetime import date
from decimal import Decimal

from src.ledger import AccountLedger
from src.strategies import NoDiscountStrategy, TieredCashbackStrategy


def test_sem_desconto_retorna_zero():
    assert NoDiscountStrategy().calcular(Decimal("500")) == Decimal("0.00")


def test_cashback_abaixo_da_faixa_usa_taxa_menor():
    assert TieredCashbackStrategy().calcular(Decimal("50")) == Decimal("0.50")


def test_cashback_exatamente_na_faixa_usa_taxa_menor():
    assert TieredCashbackStrategy().calcular(Decimal("100")) == Decimal("1.00")


def test_cashback_logo_acima_da_faixa_usa_taxa_maior():
    assert TieredCashbackStrategy().calcular(Decimal("100.01")) == Decimal("2.00")


def test_ledger_sem_estrategia_nao_da_beneficio():
    ledger = AccountLedger()
    entry = ledger.registrar_despesa("200", "mercado", date(2026, 12, 1))
    assert entry.beneficio == Decimal("0.00")


def test_ledger_aplica_estrategia_escolhida():
    ledger = AccountLedger(estrategia=TieredCashbackStrategy())
    entry = ledger.registrar_despesa("200", "mercado", date(2026, 12, 1))
    assert entry.beneficio == Decimal("4.00")
