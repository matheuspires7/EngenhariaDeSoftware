from datetime import date
from decimal import Decimal
import pytest
from src.ledger import AccountLedger, Entry, LimiteMensalExcedidoError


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
