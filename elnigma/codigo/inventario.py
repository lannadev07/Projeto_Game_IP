class Inventario:
    """Guarda a quantidade de cada coletável pego pelo jogador."""

    def __init__(self):
        self.itens = {}

    def adicionar(self, tipo, quantidade=1):
        self.itens[tipo] = self.itens.get(tipo, 0) + quantidade

    def contar(self, tipo):
        return self.itens.get(tipo, 0)

    def consumir(self, tipo, quantidade=1):
        atual = self.itens.get(tipo, 0)
        if atual < quantidade:
            return False
        self.itens[tipo] = atual - quantidade
        return True
