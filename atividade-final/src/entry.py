from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal, InvalidOperation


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
