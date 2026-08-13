class Livro:
    def __init__(self, titulo):
        self.titulo = titulo
        self.disponivel = True


class Usuario:
    def __init__(self, nome):
        self.nome = nome
        self.emprestimos = []


class Emprestimo:
    def __init__(self, livro, usuario):
        self.livro = livro
        self.usuario = usuario
        livro.disponivel = False
        usuario.emprestimos.append(self)