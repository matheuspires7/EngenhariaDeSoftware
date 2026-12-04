from dataclasses import dataclass, field, replace
from datetime import date
from decimal import Decimal, InvalidOperation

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
        try:
            valor = Decimal(str(self.valor))
        except InvalidOperation:
            raise ValueError("O valor da despesa precisa ser um número.")
        if not valor.is_finite():
            raise ValueError("O valor da despesa precisa ser um número finito.")
        if valor <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")
        if valor.as_tuple().exponent < -2:
            raise ValueError("O valor da despesa pode ter no máximo 2 casas decimais.")
        object.__setattr__(self, "valor", valor)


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
