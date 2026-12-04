from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from src.strategies import NoDiscountStrategy

LIMITE_MENSAL_PADRAO = Decimal("1000.00")


class LimiteMensalExcedidoError(ValueError):
    """Despesa faria o total do mês passar do limite."""


@dataclass(frozen=True)
class Entry:
    valor: Decimal
    descricao: str
    data: date = field(default_factory=date.today)
    beneficio: Decimal = Decimal("0.00")

    def __post_init__(self):
        if self.valor <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")


class AccountLedger:
    def __init__(self, limite_mensal=LIMITE_MENSAL_PADRAO, estrategia=None,
                 repositorio=None):
        from src.repository import InMemoryEntryRepository

        self.limite_mensal = Decimal(limite_mensal)
        self.estrategia = estrategia or NoDiscountStrategy()
        self.repositorio = repositorio or InMemoryEntryRepository()

    def total_do_mes(self, ano, mes):
        return self.repositorio.total_do_mes(ano, mes)

    def registrar_despesa(self, valor, descricao, data=None):
        valor = Decimal(valor)
        entry = Entry(valor, descricao, data or date.today(),
                      beneficio=self.estrategia.calcular(valor))
        total = self.total_do_mes(entry.data.year, entry.data.month)
        if total + entry.valor > self.limite_mensal:
            raise LimiteMensalExcedidoError(
                f"Limite mensal de R$ {self.limite_mensal} excedido.")
        self.repositorio.adicionar(entry)
        return entry
