class Pedido:
    STATUS_PERMITIDOS = ["Pendente", "Enviado", "Entregue", "Cancelado"]

    def __init__(self):
        self._status = "Pendente"

    def atualizar_status(self, novo_status):
        if novo_status not in self.STATUS_PERMITIDOS:
            raise ValueError(f"Status inválido: {novo_status}")
        self._status = novo_status

    def get_status(self):
        return self._status