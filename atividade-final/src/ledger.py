from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

LIMITE_MENSAL_PADRAO = Decimal("1000.00")  # sua decisão para o README


class LimiteMensalExcedidoError(ValueError):
    """Despesa faria o total do mês passar do limite."""


@dataclass(frozen=True)
class Entry:
    valor: Decimal
    descricao: str
    data: date = field(default_factory=date.today)

    def __post_init__(self):
        if self.valor <= 0:
            raise ValueError("O valor da despesa deve ser maior que zero.")


class AccountLedger:
    def __init__(self, limite_mensal=LIMITE_MENSAL_PADRAO):
        self.limite_mensal = Decimal(limite_mensal)
        self._lancamentos = []

    def total_do_mes(self, ano, mes):
        return sum((e.valor for e in self._lancamentos
                    if e.data.year == ano and e.data.month == mes), Decimal("0"))

    def registrar_despesa(self, valor, descricao, data=None):
        entry = Entry(Decimal(valor), descricao, data or date.today())
        total = self.total_do_mes(entry.data.year, entry.data.month)
        if total + entry.valor > self.limite_mensal:
            raise LimiteMensalExcedidoError(
                f"Limite mensal de R$ {self.limite_mensal} excedido.")
        self._lancamentos.append(entry)
        return entry
