from datetime import date
from decimal import Decimal

import pytest

from src.ledger import AccountLedger, Entry, LimiteMensalExcedidoError
from src.strategies import NoDiscountStrategy, TieredCashbackStrategy


def test_entry_com_valor_zero_gera_erro():
    with pytest.raises(ValueError):
        Entry(Decimal("0"), "café")


def test_entry_com_valor_negativo_gera_erro():
    with pytest.raises(ValueError):
        Entry(Decimal("-10"), "café")


def test_registrar_despesa_dentro_do_limite():
    ledger = AccountLedger(limite_mensal="100")
    ledger.registrar_despesa("40", "mercado", date(2026, 12, 1))
    assert ledger.total_do_mes(2026, 12) == Decimal("40")


def test_despesa_que_bate_exatamente_o_limite_e_aceita():
    ledger = AccountLedger(limite_mensal="100")
    ledger.registrar_despesa("100", "aluguel", date(2026, 12, 1))
    assert ledger.total_do_mes(2026, 12) == Decimal("100")


def test_despesa_que_ultrapassa_o_limite_e_recusada_e_nao_e_salva():
    ledger = AccountLedger(limite_mensal="100")
    ledger.registrar_despesa("80", "mercado", date(2026, 12, 1))
    with pytest.raises(LimiteMensalExcedidoError):
        ledger.registrar_despesa("30", "cinema", date(2026, 12, 2))
    assert ledger.total_do_mes(2026, 12) == Decimal("80")


def test_limite_reinicia_na_virada_do_mes():
    ledger = AccountLedger(limite_mensal="100")
    ledger.registrar_despesa("100", "novembro", date(2026, 11, 30))
    ledger.registrar_despesa("100", "dezembro", date(2026, 12, 1))
    assert ledger.total_do_mes(2026, 12) == Decimal("100")


@pytest.mark.parametrize("valor", ["abc", "NaN", "Infinity"])
def test_valor_que_nao_e_numero_finito_gera_value_error(valor):
    with pytest.raises(ValueError):
        Entry(valor, "inválido")


def test_valor_com_mais_de_duas_casas_e_recusado():
    with pytest.raises(ValueError):
        Entry("10.005", "café")


def test_valor_com_duas_casas_e_aceito_e_vira_decimal():
    entry = Entry("10.50", "café")
    assert entry.valor == Decimal("10.50")


def test_despesa_invalida_nao_altera_o_total():
    ledger = AccountLedger(limite_mensal="100")
    with pytest.raises(ValueError):
        ledger.registrar_despesa("abc", "erro", date(2026, 12, 1))
    assert ledger.total_do_mes(2026, 12) == Decimal("0")


def test_estorno_libera_o_limite_do_mes():
    ledger = AccountLedger(limite_mensal="100")
    entry = ledger.registrar_despesa("100", "aluguel", date(2026, 12, 1))
    ledger.estornar(entry)
    assert ledger.total_do_mes(2026, 12) == Decimal("0")
    ledger.registrar_despesa("100", "aluguel corrigido", date(2026, 12, 2))


def test_estornar_lancamento_inexistente_gera_erro():
    ledger = AccountLedger()
    with pytest.raises(ValueError):
        ledger.estornar(Entry("50", "nunca registrado", date(2026, 12, 1)))


def test_troca_de_estrategia_no_mesmo_ledger():
    ledger = AccountLedger(estrategia=NoDiscountStrategy())
    antes = ledger.registrar_despesa("200", "mercado", date(2026, 12, 1))
    ledger.estrategia = TieredCashbackStrategy()
    depois = ledger.registrar_despesa("200", "mercado", date(2026, 12, 2))
    assert antes.beneficio == Decimal("0.00")
    assert depois.beneficio == Decimal("4.00")


def test_cashback_de_um_centavo_arredonda_para_zero():
    ledger = AccountLedger(estrategia=TieredCashbackStrategy())
    entry = ledger.registrar_despesa("0.01", "bala", date(2026, 12, 1))
    assert entry.beneficio == Decimal("0.00")


@pytest.mark.parametrize("limite", ["0", "-100", "abc"])
def test_limite_mensal_invalido_gera_erro(limite):
    with pytest.raises(ValueError):
        AccountLedger(limite_mensal=limite)
