class Aluno:
    def __init__(self, nome):
        self.nome = nome
        self._notas = []

    def adicionar_nota(self, nota):
        self._notas.append(nota)

    def media(self):
        if len(self._notas) == 0:
            return 0
        return sum(self._notas) / len(self._notas)