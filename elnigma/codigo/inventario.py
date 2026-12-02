class Inventario:
    """conta quantos itens de cada tipo foram pegos"""

    def __init__(self):
        self._contagens = {}

    def adicionar(self, tipo, quantidade=1):
        self._contagens[tipo] = self._contagens.get(tipo, 0) + quantidade

    def contar(self, tipo):
        return self._contagens.get(tipo, 0)
