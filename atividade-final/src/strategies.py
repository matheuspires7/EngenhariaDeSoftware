from abc import ABC, abstractmethod
from decimal import Decimal, ROUND_HALF_UP

CENTAVOS = Decimal("0.01")


class DiscountStrategy(ABC):
    """Calcula o benefício de uma despesa."""

    @abstractmethod
    def calcular(self, valor: Decimal) -> Decimal:
        ...


class NoDiscountStrategy(DiscountStrategy):
    def calcular(self, valor):
        return Decimal("0.00")


class TieredCashbackStrategy(DiscountStrategy):
    def __init__(self, faixa=Decimal("100"), taxa_baixa=Decimal("0.01"),
                 taxa_alta=Decimal("0.02")):
        self.faixa = Decimal(faixa)
        self.taxa_baixa = Decimal(taxa_baixa)
        self.taxa_alta = Decimal(taxa_alta)

    def calcular(self, valor):
        # valor igual à faixa ainda usa a taxa menor
        taxa = self.taxa_baixa if valor <= self.faixa else self.taxa_alta
        return (valor * taxa).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
