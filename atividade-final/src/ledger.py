from dataclasses import replace
from datetime import date
from decimal import Decimal, InvalidOperation

from src.entry import Entry
from src.repository import InMemoryEntryRepository
from src.strategies import NoDiscountStrategy

LIMITE_MENSAL_PADRAO = Decimal("1000.00")


class LimiteMensalExcedidoError(ValueError):
    """Despesa faria o total do mês passar do limite."""


class AccountLedger:
    def __init__(self, limite_mensal=LIMITE_MENSAL_PADRAO, estrategia=None,
                 repositorio=None):
        try:
            limite = Decimal(str(limite_mensal))
        except InvalidOperation:
            raise ValueError("O limite mensal precisa ser um número.")
        if not limite.is_finite() or limite <= 0:
            raise ValueError("O limite mensal deve ser maior que zero.")
        self.limite_mensal = limite
        self.estrategia = estrategia or NoDiscountStrategy()
        self.repositorio = repositorio or InMemoryEntryRepository()

    def total_do_mes(self, ano, mes):
        return self.repositorio.total_do_mes(ano, mes)

    def registrar_despesa(self, valor, descricao, data=None):
        entry = Entry(valor, descricao, data or date.today())
        entry = replace(entry, beneficio=self.estrategia.calcular(entry.valor))
        total = self.total_do_mes(entry.data.year, entry.data.month)
        if total + entry.valor > self.limite_mensal:
            raise LimiteMensalExcedidoError(
                f"Limite mensal de R$ {self.limite_mensal} excedido.")
        self.repositorio.adicionar(entry)
        return entry

    def estornar(self, entry):
        if not self.repositorio.remover(entry):
            raise ValueError("Lançamento não encontrado para estorno.")
